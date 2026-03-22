import streamlit as st
import random
import pandas as pd
import base64
from pathlib import Path
import time

st.set_page_config(page_title="Химический тренажёр", layout="wide")

def get_base64_of_bin_file(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()


img_path = 'new_background.jpg'

try:
    img_base64 = get_base64_of_bin_file(img_path)
    
    page_bg_img = f'''
    <style>
    .stApp {{
        background-image: url("data:image/jpg;base64,{img_base64}");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }}

    .main .block-container {{
        background-color: rgba(0, 0, 0, 0.6);
        padding: 2rem;
        border-radius: 10px;
    }}

    </style>
    '''
    
    st.markdown(page_bg_img, unsafe_allow_html=True)
except FileNotFoundError:
    st.error(f"Изображение не найдено по пути: {img_path}")

st.title('Химический тренажёр', width='stretch', text_alignment='center')

prime_org = {}
complic_org = {}
prime_inorg = {}
complic_inorg = {}

with open(r'complic_elems.csv', 'r', encoding='utf-8') as complic_elements:
    for line in complic_elements:
        line = line.replace('"', '')
        clean_line = line.strip()
        parts = line.split(',')

        if len(parts) == 2:
            key = parts[0].strip()
            value = parts[1].strip()
            complic_inorg[key] = value

with open(r'prime_elems.csv', 'r', encoding='utf-8') as prime_elements:
    for line in prime_elements:
        line = line.replace('"', '')
        clean_line = line.strip()
        parts = line.split(',')

        if len(parts) == 2:
            key = parts[0].strip()
            value = parts[1].strip()
            prime_inorg[key] = value

with open(r'org_trivial.csv', 'r', encoding='utf-8') as prime_trivials:
    for line in prime_trivials:
        if 'O' not in line and 'N' not in line:
            line = line.replace('"', '')
            clean_line = line.strip()
            parts = line.split(',')

            if len(parts) == 2:
                key = parts[0].strip()
                value = parts[1].strip()
                prime_org[key] = value

with open(r'org_trivial.csv', 'r', encoding='utf-8') as complic_trivials:
    for line in complic_trivials:
        line = line.replace('"', '')
        clean_line = line.strip()
        parts = line.split(',')

        if len(parts) == 2:
            key = parts[0].strip()
            value = parts[1].strip()
            complic_org[key] = value

@st.cache_data
def caching_complic_inorg():
    return complic_inorg
cached_complic_inorg = caching_complic_inorg()

@st.cache_data
def caching_prime_inorg():
    return prime_inorg
cached_prime_inorg = caching_prime_inorg()

@st.cache_data
def caching_complic_org():
    return complic_org
cached_complic_org = caching_complic_org()

@st.cache_data
def caching_prime_org():
    return prime_org
cached_prime_org = caching_prime_org()

element_maze_complic = [
    ['▊', 'ㅤ', '▊', '▊', '▊', '▊', '▊', '▊', '▊'],
    ['▊', 'ㅤ', 'ㅤ', 'ㅤ', 'ㅤ', 'ㅤ', 'ㅤ', 'ㅤ', '▊'],
    ['▊', 'ㅤ', '▊', 'ㅤ', '▊', '▊', 'ㅤ', 'ㅤ', '▊'],
    ['▊', 'ㅤ', '▊', 'ㅤ', 'ㅤ', '▊', 'ㅤ', 'ㅤ', '▊'],
    ['▊', 'ㅤ', '▊', '▊', 'ㅤ', '▊', '▊', 'ㅤ', '▊'],
    ['▊', 'ㅤ', 'ㅤ', '▊', 'ㅤ', 'ㅤ', 'ㅤ', 'ㅤ', '▊'],
    ['▊', 'ㅤ', 'ㅤ', '▊', 'ㅤ', 'ㅤ', '▊', 'ㅤ', '▊'],
    ['▊', 'ㅤ', 'ㅤ', 'ㅤ', 'ㅤ', 'ㅤ', '▊', 'ㅤ', '▊'],
    ['▊', '▊', '▊', '▊', '▊', '▊', '▊', '◉', '▊']
    ]

element_maze_prime = [
    ['▊', 'ㅤ', '▊', '▊', '▊', '▊', '▊'],
    ['▊', 'ㅤ', 'ㅤ', 'ㅤ', 'ㅤ', 'ㅤ', '▊'],
    ['▊', 'ㅤ', '▊', '▊', '▊', 'ㅤ', '▊'],
    ['▊', 'ㅤ', 'ㅤ', '▊', 'ㅤ', 'ㅤ', '▊'],
    ['▊', 'ㅤ', 'ㅤ', '▊', 'ㅤ', '▊', '▊'],
    ['▊', 'ㅤ', 'ㅤ', 'ㅤ', 'ㅤ', 'ㅤ', '▊'],
    ['▊', '▊', '▊', '▊', '▊', '◉', '▊']
    ]

if 'game_started' not in st.session_state:
    st.session_state.game_started = False

if 'mode' not in st.session_state:
    st.session_state.mode = None

if 'difficulty' not in st.session_state:
    st.session_state.difficulty = None

if 'content' not in st.session_state:
    st.session_state.content = None

if 'current_count' not in st.session_state:
    st.session_state.current_count = 7

def start_game():
    st.session_state.game_started = True

def reset_game():
    st.session_state.game_started = False
    st.session_state.cards_started = False
    st.session_state.maze_started = False
    st.session_state.mode = None
    st.session_state.content = None
    st.session_state.difficulty = None

if 'cards_started' not in st.session_state:
    st.session_state.cards_started = False

if 'maze_started' not in st.session_state:
    st.session_state.maze_started = False

def setup_cards(count):
    st.session_state.cards_dict = list(st.session_state.cards_based_dict.items())
    random.shuffle(st.session_state.cards_dict)
    st.session_state.current_pairs_keys = dict(st.session_state.cards_dict[:count])
    st.session_state.matched_pairs = {}
    elements_names = list(st.session_state.current_pairs_keys.values())
    random.shuffle(elements_names)
    st.session_state.available_pairs_values = elements_names
    st.session_state.pairs_choice = None
    st.session_state.pairs_message = ''
    st.session_state.current_count = count

def show_maze_df():
    st.session_state.maze_message = 'Доберитесь до выхода!'
    st.write(st.session_state.maze_message)

    display = [row[:] for row in st.session_state.maze]
    for (y,x), chem in st.session_state.maze_elements.items():
        display[y][x] = chem

    y, x = st.session_state.position
    display[y][x] = '★' + display[y][x]

    df = pd.DataFrame(display)
    st.dataframe(df, width='stretch')

def move(direction):

    if st.session_state.get('game_over', False):
        st.warning('Игра закончена!')
        return

    y, x = st.session_state.position
    max_y = len(st.session_state.maze) - 1
    max_x = len(st.session_state.maze[0]) - 1

    new_y = y
    new_x = x

    if direction == 'вверх' and y > 0:
        new_y = y - 1
    elif direction == 'вниз' and y < max_y:
        new_y = y + 1
    elif direction == 'влево' and x > 0:
        new_x = x - 1
    elif direction == 'вправо' and x < max_x:
        new_x = x + 1
    else:
        st.toast('Нельзя выйти за пределы!')
        return
    
    if st.session_state.maze[new_y][new_x] == '▊':
        st.toast('Стена!')
        return
    
    if (new_y,new_x) in st.session_state.maze_elements:
        maze_key = st.session_state.maze_elements[(new_y,new_x)]
        maze_value = st.session_state.maze_based_dict[maze_key]

        if 'collected_maze_elements' not in st.session_state:
            st.session_state.collected_maze_elements = []
        
        if (new_y,new_x) not in [pos for pos, _, _ in st.session_state.collected_maze_elements]:
            st.session_state.collected_maze_elements.append(((new_y,new_x), maze_key, maze_value))
            st.toast(f'Найден новый предмет: {maze_key}')
            del st.session_state.maze_elements[(new_y,new_x)]
    st.session_state.position = (new_y,new_x)
    time.sleep(0.3)
    st.rerun()

if not st.session_state.game_started:
    st.write('Добро пожаловать на сайт!\nЗдесь находятся два режима, позволяющие комфортно повторить пройденную информацию.')
    st.markdown('*Режимы:*\n1. *Карточки* — выбор правильного соответствия среди предложенных вариантов.\n2. *Лабиринт* — поиск элементов в лабиринте и их последующее соответствие с названием.')
    st.markdown('*Темы:*\n1. *Химические элементы* — запоминание знаков и названий химических элементов Периодической системы.\n2. *Тривиальные названия органических веществ* — запоминание тривиальных названий важнейших органических соединений.')
    st.markdown('*Уровни сложности:*\n1. *Базовый* — уменьшенное количество соответствий, "базовый минимум" для ознакомления.\n2. *Расширенный* — более широкий спектр соответствий, выход за рамки программы.')
    st.markdown('*Рекомендации по использованию:*\n Режим "Лабиринт" удобен для проверки знаний учеников на уроке. Режим "Карточки" может быть полезен для самостоятельного повторения материала учащимися.')

    menu_col1, menu_col2, menu_col3 = st.columns(3)

    with menu_col1:
        mode = st.radio('Режим:', ['Карточки', 'Лабиринт'],
                        key='mode_select')
        st.session_state.mode = mode

    with menu_col2:
        content = st.radio('Тема:', ['Химические элементы', 'Тривиальные названия органических веществ'],
                                     key='content_select')
        st.session_state.content = content

    with menu_col3:
        difficulty = st.radio('Уровень сложности:', ['Базовый', 'Расширенный'],
                              key='difficulty_select')
        st.session_state.difficulty = difficulty
        
    if st.button('Применить настройки', type='primary'):
        if st.session_state.mode == 'Карточки':

            st.session_state.cards_started = True
            st.session_state.current_pairs_keys = {}
            st.session_state.matched_pairs = {}
            st.session_state.available_pairs_values = []
            st.session_state.pairs_choice = None
            st.session_state.pairs_message = ''
            st.session_state.cards_based_dict = {}
            st.session_state.cards_dict = []

            if st.session_state.content == 'Химические элементы':
                st.header('Знаки химических элементов и их названия', anchor=None, text_alignment='center')
                if st.session_state.difficulty == 'Базовый':
                    st.session_state.cards_based_dict = prime_inorg
                else: st.session_state.cards_based_dict = complic_inorg
            else:
                st.header('Формулы органических веществ и их тривиальные названия', anchor=None, text_alignment='center')
                if st.session_state.difficulty == 'Базовый':
                    st.session_state.cards_based_dict = prime_org
                else: st.session_state.cards_based_dict = complic_org
        else:

            st.session_state.maze_started = True
            st.session_state.maze_based_dict = {}
            st.session_state.maze_elements = {}
            st.session_state.position = (0,1)
            st.session_state.game_over = False
            st.session_state.empty_cells = []
            st.session_state.collected_maze_elements = []
            wall_sign = '▊'
            empty_sign = 'ㅤ'
            st.session_state.maze_message = ''
            
            if st.session_state.content == 'Химические элементы':
                if st.session_state.difficulty == 'Базовый':
                    st.session_state.maze_based_dict = prime_inorg
                    st.session_state.maze = [row[:] for row in element_maze_prime]
                    st.session_state.final_position = (6,5)
                else:
                    st.session_state.maze_based_dict = complic_inorg
                    st.session_state.maze = [row[:] for row in element_maze_complic]
                    st.session_state.final_position = (8,7)
            else:
                if st.session_state.difficulty == 'Базовый':
                    st.session_state.maze_based_dict = prime_org
                    st.session_state.maze = [row[:] for row in element_maze_prime]
                    st.session_state.final_position = (6,5)
                else:
                    st.session_state.maze_based_dict = complic_org
                    st.session_state.maze = [row[:] for row in element_maze_complic]
                    st.session_state.final_position = (8,7)

            empty_cells = st.session_state.empty_cells
            for y in range(len(st.session_state.maze)):
                for x in range(len(st.session_state.maze[y])):
                    if st.session_state.maze[y][x] == 'ㅤ':
                        if (y,x) != st.session_state.position:
                            empty_cells.append((y,x))

            empty_count = len(empty_cells)
            maze_symbols = list(st.session_state.maze_based_dict.keys())
            symbols_count = len(maze_symbols)

            if empty_count > 0 and symbols_count > 0:
                probability = min(symbols_count / empty_count * 0.85, 0.95)
            else: probability = 0

            random.shuffle(maze_symbols)
            symbols_index = 0

            for y, x in empty_cells:
                if random.random() < probability:
                    if symbols_index < symbols_count:
                        st.session_state.maze_elements[(y,x)] = maze_symbols[symbols_index]
                        symbols_index += 1
    
            start_position = st.session_state.position
            if start_position in st.session_state.maze_elements:
                del st.session_state.maze_elements[start_position]
        start_game()
        st.rerun()

if st.session_state.maze_started:
    show_maze_df()

    st.subheader('Управление')
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if st.button('Вверх', disabled=st.session_state.get('game_over', False)):
            move('вверх')
    
    with col2:
        if st.button('Вниз', disabled=st.session_state.get('game_over', False)):
            move('вниз')

    with col3:
        if st.button('Влево', disabled=st.session_state.get('game_over', False)):
            move('влево')

    with col4:
        if st.button('Вправо', disabled=st.session_state.get('game_over', False)):
            move('вправо')

    if st.session_state.position == st.session_state.final_position:
        st.session_state.game_over = True
        st.write('Лабиринт пройден!')
        st.write(f'Элементов собрано: {len(st.session_state.collected_maze_elements)}')

    if st.button('Новая игра'):
        st.session_state.game_over = False
        st.session_state.maze_elements = {}
        maze_symbols = list(st.session_state.maze_based_dict.keys())
        random.shuffle(maze_symbols)

        empty_cells = st.session_state.empty_cells
        for y in range(len(st.session_state.maze)):
            for x in range(len(st.session_state.maze[y])):
                if st.session_state.maze[y][x] == 'ㅤ':
                    if (y,x) != st.session_state.position:
                        empty_cells.append((y,x))

        empty_count = len(empty_cells)

        maze_symbols = list(st.session_state.maze_based_dict.keys())
        symbols_count = len(maze_symbols)

        if empty_count > 0 and symbols_count > 0:
            probability = min(symbols_count / empty_count * 0.85, 0.95)
        else: probability = 0

        random.shuffle(maze_symbols)
        symbols_index = 0

        for y, x in empty_cells:
            if random.random() < probability:
                if symbols_index < symbols_count:
                    st.session_state.maze_elements[(y,x)] = maze_symbols[symbols_index]
                    symbols_index += 1
        st.session_state.position = (0,1)
        st.session_state.collected_maze_elements = []
        st.rerun()

    st.write('Найденные элементы')
    if 'collected_maze_elements' not in st.session_state:
        st.session_state.collected_maze_elements = []
    if 'show_names' not in st.session_state:
        st.session_state.show_names = False

    col_1, col_2 = st.columns([1, 3])
    with col_1:
        if st.button('Показать результаты'):
            st.session_state.show_names = not st.session_state.show_names

    with col_2:
        if st.session_state.show_names:
            st.info('Режим ответов: показаны названия элементов')
        else: st.info('Режим проверки: названия элементов скрыты')

    if st.session_state.collected_maze_elements:
        collected_data = []
        for index, item in enumerate(st.session_state.collected_maze_elements, 1):
            pos, maze_key, maze_value = item
            if st.session_state.show_names:
                display_value = maze_value
            else: display_value = '???'
            collected_data.append({
                '№': index,
                'Символ': maze_key,
                'Название': display_value
            })
        st.dataframe(collected_data, width='stretch')
        if not st.session_state.show_names:
            st.write('Нажмите на кнопку "Показать результаты", чтобы увидеть правильный ответ')
    else: st.info('Пока ничего не найдено. Исследуйте лабиринт!')

if st.session_state.cards_started:

    size_difficulty = st.radio(
    'Выбери количество карточек:',
    ['5 пар', '7 пар', '10 пар'],
    horizontal=True
    )

    if st.button('Применить настройки'):
        if size_difficulty == '5 пар':
            count = 5
        elif size_difficulty == '7 пар':
            count = 7
        else:
            count = 10
        setup_cards(count)
        st.rerun()
    
    if st.session_state.cards_started and st.session_state.current_pairs_keys:
        progress = len(st.session_state.matched_pairs) / len(st.session_state.current_pairs_keys)
        st.progress(value=progress)
    else: st.progress(value=0.0)

    col1_cards, col2_cards = st.columns(2)

    with col1_cards:
        if st.session_state.cards_started:
            st.subheader('Символьные значения', text_alignment='center')
        for key_sign in st.session_state.current_pairs_keys.keys():
            if key_sign in st.session_state.matched_pairs:
                st.markdown(f'*значение {key_sign} сопоставлено*', text_alignment='center')
            else:
                button_type = 'primary' if st.session_state.pairs_choice == key_sign else 'secondary'
                if st.button(key_sign, key=f'key_sign_{key_sign}', type = button_type, use_container_width=True):
                    st.session_state.pairs_choice = key_sign
                    st.rerun()

    with col2_cards:
        if st.session_state.cards_started:
            st.subheader('Названия', text_alignment='center')
        for value_name in list(st.session_state.available_pairs_values):
            if value_name in st.session_state.matched_pairs.values():
                st.markdown(f'*название "{value_name}" сопоставлено*', text_alignment='center')
            else:
                disabled = st.session_state.pairs_choice is None
                if st.button(value_name, key=f'values_name_{value_name}', disabled=disabled, use_container_width=True):
                    key_sign = st.session_state.pairs_choice
                    right_value_name = st.session_state.cards_based_dict.get(key_sign)
                    if right_value_name == value_name:
                        st.session_state.matched_pairs[key_sign] = value_name
                        if st.session_state.matched_pairs != st.session_state.current_pairs_keys:
                            st.session_state.pairs_message = 'Правильно! Молодец!'
                        else: st.session_state.pairs_message = 'Раунд пройден!'
                    else: st.session_state.pairs_message = 'Не совсем верно, подумай ещё!'
                    st.session_state.pairs_choice = None
                    st.rerun()

    if st.session_state.pairs_message:
        st.write(st.session_state.pairs_message)
        st.session_state.pairs_message = ''

    if (len(st.session_state.matched_pairs) == len(st.session_state.current_pairs_keys)) and len(st.session_state.current_pairs_keys) > 0:
        if st.button('Начать новый раунд'):
            st.session_state.cards_started = True
            setup_cards(st.session_state.current_count)
            st.rerun()

if st.button('Вернуться в главное меню'):
    reset_game()
    st.rerun()

st.markdown(
    '<p style="text-align: right; opacity: 0,5; font-size: 12px;">Проект подготовлен на конкурс методических работ обучающихся "Формула дидактики" в рамках Петербургского международного образовательного форума</p>',
    unsafe_allow_html=True
)