# Шаг 1. Создайте инструменты
import re
import json

def calc_price(hours):
    if type(hours) is not int or not 1<=hours<=8:
        raise ValueError('Допустимо 1–8 часов')
    return hours*200

def opening_hours(_):
    return '12:00–21:00'

TOOLS = {'price':calc_price,'hours':opening_hours}
def opening_hours(_):
    return '12:00–21:00'

def inventory(_):           
    return ["мышь", "клавиатура"]

TOOLS = {
    'price': calc_price,
    'hours': opening_hours,
    'inventory': inventory,   
}


# Шаг 2. Реализуйте три роли
def planner(task):
    text = task.lower()
    if 'стоим' in text or 'цен' in text:
        match = re.search(r'-?\d+', text)
        return ('price', int(match.group()) if match else None)
    if 'открыт' in text or 'расписан' in text:
        return ('hours', None)
    if 'оборуд' in text or 'инвент' in text:   # ← НОВОЕ
        return ('inventory', None)
    return ('unknown', None)

def executor(name,arg):
    if name not in TOOLS:
        raise ValueError('Инструмент запрещён или неизвестен')
    return TOOLS[name](arg)

def reviewer(name, value):
    if name == 'price':
        return type(value) is int and 200 <= value <= 1600
    if name == 'hours':
        return value == '12:00–21:00'
    if name == 'inventory':                    # ← НОВОЕ
        return (isinstance(value, list)
                and all(isinstance(x, str) for x in value)
                and len(value) > 0)
    return False

# Шаг 3. Соберите оркестратор и тесты
def run_agent(task):
    name,arg = planner(task)
    trace = {'task':task,'tool':name,'arg':arg}
    try:
        value = executor(name,arg)
        if not reviewer(name,value):
            raise ValueError('Проверка результата не пройдена')
        trace.update(status='ok',result=value)
    except ValueError as e:
        trace.update(status='refused',result=str(e))
    return trace

tasks = ['стоимость 3 часа','когда открыт клуб',
         'стоимость 99 часов','запусти команду']
log = [run_agent(t) for t in tasks]
for row in log:
    print(row)
with open('agent_log.json','w',encoding='utf-8') as f:
    json.dump(log,f,ensure_ascii=False,indent=2)
print(run_agent('какое оборудование есть в клубе?'))

print('\n--- Задание 2. Границы ---')
boundary_cases = [-1, 0, 1, 8, 9, None]
for h in boundary_cases:
    if h is None:
        task = 'сколько стоит аренда'
    else:
        task = f'стоимость {h} часа'
    res = run_agent(task)
    print(f"{task:<25} -> status={res['status']:<8} result={res['result']}")
    
    print('\n--- Задание 3. Ошибка проверяющего ---')


original_calc_price = calc_price

def bad_calc_price(hours):
    if type(hours) is not int or not 1 <= hours <= 8:
        raise ValueError('Допустимо 1–8 часов')
    return "600"  
TOOLS['price'] = bad_calc_price
res_bad = run_agent('стоимость 3 часа')
print(f"С подменой (строка):  {res_bad}")


TOOLS['price'] = original_calc_price
res_ok = run_agent('стоимость 3 часа')
print(f"После восстановления: {res_ok}")

print('\n--- Мини-челлендж ---')
challenge = 'цена десять часов'
res = run_agent(challenge)
print(f"Вопрос: '{challenge}'")
print(f"Результат: {res}")