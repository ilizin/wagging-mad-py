import requests
import re
import sys

from datetime import date
import time

from rich.text import Text
from rich.console import Console
from rich.table import Table
from rich.align import Align
from rich.panel import Panel
from rich import print
from threading import Thread
from threading import Thread

from prompt_toolkit.formatted_text import HTML
from prompt_toolkit.shortcuts import choice, set_title, clear
from prompt_toolkit.styles import Style
from prompt_toolkit import prompt, print_formatted_text
from prompt_toolkit.completion import WordCompleter
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.validation import Validator

def flush_input():
    try:
        import msvcrt
        while msvcrt.kbhit():
            msvcrt.getch()
    except ImportError:
        import sys, termios    #for linux/unix
        termios.tcflush(sys.stdin, termios.TCIOFLUSH)
    
def get_data(url):
    try:
        response = requests.get(url, timeout=20)
        response.raise_for_status()
        response_json = response.json()
        return response_json
    except requests.exceptions.HTTPError as errh:
        print(f"Error HTTP: {errh}")
    except requests.exceptions.ConnectionError as errc:
        print(f"ConnectionError: {errc}")
    except requests.exceptions.Timeout as errt:
        print(f"Timeout: {errt}")
    except requests.exceptions.RequestException as err:
        print(f"RequestException: {err}")
    except ValueError:
        print("The response received is not a valid JSON")
    return None

def set_terminal_size(rows: int, columns: int) -> None:
    sys.stdout.write(f"\x1b[8;{rows};{columns}t")
    sys.stdout.flush()
    
dog_parks_url = "https://datos.madrid.es/dataset/300094-0-areas-caninas/resource/300094-0-areas-caninas/download/300094-0-areas-caninas.json"
madrid_districts_url = "https://datos.madrid.es/api/3/action/datastore_search?resource_id=300497-3-distritos-municipales-madrid"
madrid_neighborhood_url = "https://datos.madrid.es/api/3/action/datastore_search?resource_id=300496-4-barrios-madrid"

bindings = KeyBindings()
bindings2 = KeyBindings()
bindings3 = KeyBindings()
bindings4 = KeyBindings()

@bindings4.add('<any>') 
def _(event):
    pass
@bindings.add("escape")
def _(event):
    event.app.exit()
    
@bindings2.add("escape")
def _(event):
    event.app.exit(result='exit')
    
@bindings2.add('a')
def _(event):
    event.app.exit(result='exit')
    
flag = True
def threaded_function(arg):
   
   step = 1
   while flag:
       if step == 1:
           align = Align('Loading data.', align='center', vertical='middle', height=40)
       if step == 2:
           align = Align(' Loading data..', align='center', vertical='middle', height=40)
       if step == 3:
           align = Align('  Loading data...', align='center', vertical='middle', height=40)
       if step == 4:
           align = Align('   Loading data....', align='center', vertical='middle', height=40)
       if step == 5:
           align = Align('    Loading data.....', align='center', vertical='middle', height=40)
           step = 0
       console.print(align)
       time.sleep(0.5)
       step = step + 1
   #align = Align('This is a terminal application. Please keep your terminal window at its current size while this', align='center', vertical='middle', height=40)
   #console.print(align)
   #print(Panel("Hello, [red]World!"))
   panel = Panel(Text("This is a terminal application. Please keep your terminal window at its current size while this", justify="right"))
   align = Align(panel, align='center', vertical='middle', height=40)
   print(align)
   input()

clear()

set_title("WaggingMadPy")
console = Console()
set_terminal_size(40, 110)

thread = Thread(target = threaded_function, args = (10, ))
thread.start()
flush_input()
dog_parks_json = get_data(dog_parks_url)
districts_json = get_data(madrid_districts_url)
neighborhood_json = get_data(madrid_neighborhood_url)
flag = False
thread.join()
flush_input()  

   
districts = []
districts_code = []
for temp in districts_json['result']['records']:
    districts.append(temp['NOMBRE'])
    districts_code.append(temp['COD_DIS_TX'])
    
neighborhoods = []
neighborhoods_code = []
for temp in neighborhood_json['result']['records']:
    neighborhoods.append(temp['NOMBRE'])
    neighborhoods_code.append(temp['COD_BAR'])

style = Style.from_dict(
    {
        "frame.border": "#ff4444",
        "selected-option": "bold",
        "bottom-toolbar": "#ffffff bg:#333333 noreverse",
    }
)

def draw_table(title, dog_parks_json, console, table_type, answer, code):
    table = Table(title = title)
    if table_type != 'district':
        table.add_column("District", style="cyan", no_wrap=True)
    if table_type != 'neighborhood': 
        table.add_column("Neighborhood", style="cyan", no_wrap=True)
    table.add_column("Address", style="magenta")
    if table_type != 'postal_code':
        table.add_column("Postal code", justify="center", style="green")
    table.add_column("Installation date", style="magenta")
    table.add_column("State", justify="center", style="green")
    count = 0
    for temp in dog_parks_json:
        installationDateMillis = temp['FECHA_INSTALACION']
        if installationDateMillis != None:
            installationDateStr = installationDateMillis[:10]
        else:
            installationDateStr = ""
        address = temp['TIPO_VIA'].strip() if temp['TIPO_VIA'] != None else ""
        streetName = temp['NOM_VIA'].strip() if temp['NOM_VIA'] != None else ""
        address += " " + streetName
        address += " " + temp['NUM_VIA'].strip() if temp['NUM_VIA'] != None else ""
        
        postal_code = ""
        if table_type != 'postal_code':
            postal_code = temp['COD_POSTAL'].strip() if temp['COD_POSTAL'] != None else ""
        estado = ""
        if temp['ESTADO'].strip().lower() == "operativo":
            estado = "IN SERVICE"
        
        if table_type == 'district' and temp['DISTRITO'] != None and temp['COD_DISTRITO'].strip() == code.strip():
            table.add_row(temp['BARRIO'].strip(), address, postal_code, installationDateStr, estado)  
            count += 1
        if table_type == 'postal_code' and temp['COD_POSTAL'] != None and temp['COD_POSTAL'].strip().lower() == answer.strip().lower():  
            table.add_row(temp['DISTRITO'].strip(), temp['BARRIO'].strip(), address, installationDateStr, estado) 
            count += 1
        if table_type == 'neighborhood' and temp['BARRIO'] != None and temp['COD_BARRIO'].strip() == code.strip():  
            table.add_row(temp['DISTRITO'].strip(), address, postal_code, installationDateStr, estado) 
            count += 1   
        if table_type == 'address' and answer.lower().strip() in streetName.lower():  
            table.add_row(temp['DISTRITO'].strip(), temp['BARRIO'].strip(), address, postal_code, installationDateStr, estado) 
            count += 1   
    if count > 0:
        align = Align(table,'center')
        console.print(align)
    else:
        align = Align(Text("No results match your search criteria."),'center')
        console.print(align)
    print()

def build_prompt(prompt_message, toolbar_message, bindings, completer, validator):
    return prompt(prompt_message,
            style = style, 
            show_frame = True,
            bottom_toolbar=HTML(toolbar_message),
            multiline = False,
            key_bindings = bindings,
            completer = completer,
            validator = validator,
            validate_while_typing = False
        )

def is_valid_district(text):
    for temp in districts:
        if text.strip().lower() == temp.strip().lower():
            return True
    return False

def is_valid_neighborhood(text):    
    for temp in neighborhoods:
        if text.strip().lower() == temp.strip().lower():
            return True
    return False
    
def is_valid_postal_code(text):
    return re.search("^28[0-9][0-9][0-9]", text.strip())

def is_valid_address(text):
    return len(text.strip()) >= 3
    
district_validator = Validator.from_callable(
    is_valid_district,
    error_message = "The district is not valid",
    move_cursor_to_end = True
)

postal_code_validator = Validator.from_callable(
    is_valid_postal_code,
    error_message = "The postal code is not valid",
    move_cursor_to_end = True
)

neighborhood_validator = Validator.from_callable(
    is_valid_neighborhood,
    error_message = "The neighborhood is not valid",
    move_cursor_to_end = True
)

address_validator = Validator.from_callable(
    is_valid_address,
    error_message = "Minimum 3 characters required",
    move_cursor_to_end = True
)

districts_completer = WordCompleter(districts, ignore_case = True)
neighborhoods_completer = WordCompleter(neighborhoods, ignore_case = True)

while (True):
    clear()

    set_terminal_size(40, 105)
    print()
    print_formatted_text(HTML('<b> In Madrid, dog areas (áreas caninas or pipicanes) are designated, fenced-in public spaces located</b>'))
    print_formatted_text(HTML('<b> within urban parks and green areas where dogs are legally allowed to run, play, and socialize </b>'))
    print_formatted_text(HTML('<b> completely off-leash. Maintained by the city council, these enclosures offer a safe environment </b>')) 
    print_formatted_text(HTML('<b> away from traffic and general footpaths, helping pet owners integrate their dogs harmoniously into </b>'))
    print_formatted_text(HTML('<b> urban life.</b>'))
    print()
    print_formatted_text(HTML('<b> This is a terminal application. Please keep your terminal window at its current size while this</b>'))
    print_formatted_text(HTML('<b> application is running. Resizing the window may disrupt the interface layout and affect functionality.</b>'))

    
    result = choice(
        message = HTML("\U0001F436 <u>Search for dog parks in Madrid</u>:"),
        options = [
            ("district", "District"),
            ("neighborhood", "Neighborhood"),
            ("postal", "Postal code"),
            ("address", "Address"),
            ("all", "All"),
        ],
        style = style,
        bottom_toolbar = HTML(
            " Press <b>[Up]</b>/<b>[Down]</b> to select, <b>[Enter]</b> to accept, <b>[Esc]</b> to exit."
        ),
        key_bindings = bindings2,
        show_frame = True,
    )       

    if result == 'district':
        answer = build_prompt("Enter a valid Madrid district: ", 
                              " Press <b>[Space]</b> to see all the districts, <b>[Up]</b>/<b>[Down]</b> to select, <b>[Enter]</b> to accept, <b>[Esc]</b> to cancel.", 
                              bindings, districts_completer, district_validator)
        if answer != None:
            print();
            for index in range(len(districts)):
                if answer.strip().lower() == districts[index].strip().lower():
                    break;
            draw_table("Dog areas - District:" + answer, dog_parks_json, console, 'district', answer, districts_code[index])   
            
    if result == 'neighborhood':
        answer = build_prompt("Enter a valid Madrid neighborhood: ", 
                              " Press <b>[Space]</b> to see all the neighborhoods, <b>[Up]</b>/<b>[Down]</b> to select, <b>[Enter]</b> to accept, <b>[Esc]</b> to cancel.", 
                              bindings, neighborhoods_completer, neighborhood_validator)
        if answer != None:
            print();
            for index in range(len(neighborhoods)):
                if answer.strip().lower() == neighborhoods[index].strip().lower():
                    break;
            draw_table("Dog areas - Neighborhood:" + answer, dog_parks_json, console, 'neighborhood', answer, neighborhoods_code[index])   
    
    if result == 'address':
        answer = build_prompt("Enter a Madrid address: ", 
                              " Press <b>[Enter]</b> to accept, <b>[Esc]</b> to cancel.", 
                              bindings, None, address_validator)
        if answer != None:
            print();
            draw_table("Dog areas - Address:" + answer, dog_parks_json, console, 'address', answer, None)   
           
    if result == 'all':
        table = Table(title="Dog areas")
        table.add_column("District", justify="center", style="green")
        table.add_column("Neighborhood", style="cyan")
        table.add_column("Address", style="magenta")
        table.add_column("State", style="magenta")
        for elem in dog_parks_json:
            dist = elem['DISTRITO'].strip()
            bb = elem['BARRIO'].strip()
            via = elem['TIPO_VIA']
            if via == None:
                via = ""
            else:
                via = via + " " + elem['NOM_VIA'].strip() + " " + elem['NUM_VIA'].strip()
            st = elem['ESTADO']
            if st == None: 
                st = ""
            table.add_row(dist, bb, via, st)
        align = Align(table,'center')
        console.print(align)           
        input()
            
    if result == 'postal':
        answer = build_prompt("Enter a valid Madrid postal code: ", 
                              " Press <b>[Enter]</b> to accept, <b>[Esc]</b> to cancel.", 
                              bindings, None, postal_code_validator)
        if answer != None:
            print();
            draw_table("Dog areas - Postal code:" + answer, dog_parks_json, console, 'postal_code', answer, None)     
     
    if result == 'exit':
        break;
clear()