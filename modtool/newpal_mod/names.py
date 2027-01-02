"""What the fields mean. Shown in Traditional Chinese.

sure: 'G' seen in the running game, 'C' read from the program or the files, '?' a guess.
type: num, script, thing, spell, bits, text, kind, or None (shown, not editable).
"""
from . import places, story
from .commands import COMMANDS, STORY

NONE = (61439, 65535)      # "nothing" where a number of a record is expected

THING = {  # tag 0001: (number, value)
    0: ('對象（1 倒下的隊友，3 全體）', 'num', 'C'), 1: ('平時使用的腳本', 'script', 'C'), 2: ('戰鬥中使用的腳本', 'script', 'G'),
    3: ('裝備時的腳本', 'script', 'C'), 4: ('投擲時的腳本', 'script', 'C'), 5: ('耗 MP', 'num', 'G'), 6: ('每個可用次數', 'num', 'C'),
    7: ('已用次數', 'num', 'C'), 8: ('誰能用、能否賣或投擲', 'bits', 'C'), 9: ('價格', 'num', 'G')}
BITS = [(1, '可賣（法術：不明）'), (2, '可投擲（法術：對敵人）'), (0x80, '李逍遙'), (0x40, '趙靈兒'), (0x20, '林月如'), (0x10, '阿奴'), (8, '蛇形趙靈兒')]
BASE = {5: '等級', 11: '目前經驗', 16: '最大 HP', 17: 'HP', 22: '最大 MP', 23: 'MP', 29: '武術', 35: '靈力', 41: '防禦', 47: '身法', 53: '吉運',
        59: '受毒傷害 %', 65: '受風傷害 %', 71: '受雷傷害 %', 77: '受水傷害 %', 83: '受火傷害 %', 89: '受土傷害 %', 95: '特殊攻擊的靈力'}
PERSON = {k: (v, 'num', 'G' if k in (16, 17, 22, 23, 29, 35, 41, 47, 53, 59, 65, 71, 77, 83, 89) else 'C') for k, v in BASE.items()}
PERSON.update({
    4: ('最高等級', 'num', '?'), 10: ('升級所需經驗', 'num', 'G'), 101: ('HP 低於幾 % 會想逃', 'num', 'C'), 107: ('同一回合再行動一次的機率 %', 'num', 'C'), 125: ('靈葫點數', 'num', 'C'),
    180: ('招式（回合腳本）', 'script', 'C'), 182: ('受傷、倒下的腳本', 'script', '?'), 187: ('攻擊腳本', 'script', 'C'), 188: ('腳本 188', 'script', '?'),
    190: ('給的經驗', 'num', 'G'), 219: ('給的錢', 'num', 'G'), 203: ('可偷的錢', 'num', 'C'), 205: ('第一格：數量', 'num', 'G'), 206: ('第一格：東西（偷必中）', 'thing', 'G'),
    208: ('第二格：數量', 'num', 'G'), 209: ('第二格：東西（偷或掉落）', 'thing', 'G'), 211: ('第三格：數量', 'num', 'G'), 212: ('第三格：東西（只掉落）', 'thing', 'G'),
    220: ('會的法術', 'spell', 'G'), 221: ('穿的裝備', 'thing', 'C')})
PAIRS = {16: 17, 22: 23}   # the maximum and the present value: changed together for heroes and monsters
DAMAGE = {  # field 2015: (kind, power)
    0: '直接加減 HP（正的補血）', 1: '我方普通攻擊', 2: '我方攻擊 40 %（全體）', 3: '我方攻擊 40 %（兩下）', 4: '我方攻擊 36 %', 5: '我方爆擊 200 %', 6: '我方爆擊 100 %（兩下）',
    7: '我方爆擊 90 %（全體）', 8: '我方攻擊 76 %', 11: '劍術', 12: '酒神（MP × 9）', 13: '拳腳', 16: '武神', 21: '毒', 22: '風', 23: '雷', 24: '水', 25: '火', 26: '土',
    51: '怪物普通攻擊', 52: '怪物爆擊', 61: '怪物特殊攻擊'}
DAMAGE_SURE = {1, 2, 5, 11, 12, 13, 16, 21, 22, 23, 24, 25, 26, 51}
ANYONE = {0x7EFF1000: '自己', 0x7EFF1001: '對象'}
HEROES = {0: '李逍遙', 1: '趙靈兒', 2: '林月如', 3: '阿奴', 4: '巫后'}


def who(number):
    return ANYONE.get(number)


ROLE_FIELDS = [('在哪張地圖', None, 'G'), ('人物編號', None, 'G'), ('外形', 'look', 'G'), ('動作方式', 'pose', 'C'), ('面向', 'pose', 'C'), ('位置 x', 'num', 'G'), ('位置 y', 'num', 'G'),
               ('對話或碰到時的事件', 'event', 'G'), ('走路路線（0 = 不走）', 'path', 'C'), ('從路線的第幾步開始', None, 'C'), ('性質', 'bits', '?'), ('沒有用到', None, 'C'), ('沒有用到', None, 'C')]
ROLE_BITS = [(0x8000, '一開始就在'), (0x2000, '碰到就發生'), (0x4000, '可以穿過'), (0x0010, '一定擋路'), (0x0800, '對話時轉身'), (0x0100, '有影子'), (0x1000, '動作一直重複'),
             (0x0400, '半透明'), (0x0002, '畫在最下面'), (0x0020, '滑鼠移上去沒有記號')]
SCENE_FIELDS = [('地圖編號', None, 'G'), ('圖片編號', None, 'C'), ('特效', 'bits', 'G'), ('基本速度', None, 'C'), ('每張圖的時間', None, 'C'), ('遇敵組別', None, 'C'), ('地圖組別', None, 'C')]
SCENE_BITS = [(0x0100, '下雪'), (0x0800, '熱氣')]


def bits(record):
    return {'role': ROLE_BITS, 'scene': SCENE_BITS}.get(record.kind, BITS)


def group(record):
    """The list a record belongs to."""
    if record.kind == 'thing':
        return 'spell' if record.file == 8 else 'item'
    if record.kind == 'person':
        return {4: 'hero', 5: 'monster'}.get(record.file, 'level')
    return record.kind


# What a level-up gives is forced into these limits by the program, whatever the file says (seen in the game: 100 became 15)
LEVEL = {16: (10, 15), 22: (7, 17), 29: (4, 5), 35: (4, 4), 41: (2, 3), 47: (2, 3), 53: (10, 15)}
LENGTH = {('spell', 0xF000): (5, '超過 5 個字，Steam 版會和 MP 數字重疊；超過 7 個字，DVD 版會超出框線'),
          ('spell', 0xF001): (42, '說明框只放得下 42 個字，多的會跑到畫面左上角'), ('item', 0xF001): (39, '說明框只放得下 39 個字，多的會跑到畫面左上角')}
ITEM_NAME = 10      # bytes of Big5. The item and equipment pages freeze the game with one more (DVD; seen: 11 and 12 freeze, 10 is fine). Steam does not freeze, the count moves into the next column


def warning(record, place, value):
    if record.kind == 'event' and value == 1 and record.fields[place].tag >= story.MONEY and record.fields[place].value[1] > story.MOST_MONEY:
        return '超過 %d，遊戲會讀成負的：這是原版的錯誤，永遠買不成。改小就能買' % story.MOST_MONEY, True
    if record.kind == 'event' and isinstance(record.fields[place].value, str):
        lines = story.lines(record.fields[place].value)
        return ('會排成 %d 行。原版最多 %d 行，再多的沒在遊戲裡試過' % (lines, story.MOST_LINES), True) if lines > story.MOST_LINES else None
    """(text, True when the present value is outside what works) or None"""
    field = record.fields[place]
    low, where = field.tag & 0xFFFF, group(record)
    if value is None and (where, low) in LENGTH:
        most, text = LENGTH[where, low]
        return (text, True) if len(field.value) > most else None
    if where == 'level' and low == 0x1001 and value == 1 and field.value[0] in LEVEL:
        a, b = LEVEL[field.value[0]]
        out = not a <= field.value[1] <= b
        if a == b:
            return '遊戲固定給 %d，改這裡沒有效果' % a, out
        return '遊戲只會給 %d 到 %d%s' % (a, b, '，超出的會被拉回' if out else ''), out
    return None


def title(record, name):
    if group(record) == 'level' and record.number >= 200000:
        hero, level = divmod(record.number - 200000, 100)
        return '%s 升到 %d 級' % (HEROES.get(hero, '主角 %d' % hero), level)
    if record.kind == 'script':
        return '腳本 %d' % record.number
    if record.kind == 'role':
        return '人物 %d' % record.number
    if record.kind == 'scene':
        return '地圖 %d' % record.number
    if record.kind == 'event':
        words = next((story.plain(f.value) for f in record.fields[1:] if f.tag - story.MARK in story.EDIT), '')
        return '事件 %d%s' % (record.number, '：' + words[:24] + ('…' if len(words) > 24 else '') if words else '')
    return name or '（沒有名字）'


def describe(record, place):
    """[(value number, label, type, sure, flip)] for the field at `place`; flip: shown with the sign turned round."""
    field = record.fields[place]
    low = field.tag & 0xFFFF
    if place == 0:
        return []
    if record.kind == 'role':
        label, kind, sure = ROLE_FIELDS[low - places.ROLE]
        return [(0, label, kind, sure, False)]
    if record.kind == 'scene':
        label, kind, sure = SCENE_FIELDS[low - places.SCENE]
        return [(0, label, kind, sure, False)]
    if record.kind == 'event':
        if low == story.MARK + story.GIFT:
            return [(0, '給的東西', 'thing', 'G', False), (1, '幾個（負的是拿走）', 'num', 'C', False)]
        if low == story.MARK + story.START_FIGHT:
            number = field.value[0]
            if 2000 <= number < 3000:
                return [(0, '開打：哪一場戰鬥', 'fight', 'G', False)]
            if number >= 59000:
                return [(None, '打開賣東西的畫面', None, 'G', False)]
            return [(0, '打開哪一間商店', 'shop', 'G', False)] if number >= 58000 else [(0, '執行戰鬥腳本（給東西、學法術…）', 'run', 'C', False)]
        if low - story.MONEY in story.AMOUNTS:
            return [(1, {story.GET: '得到的錢', story.PAY: '付出的錢', story.SHORT: '錢不超過多少就走另一條路'}[low - story.MONEY], 'money', 'G' if low == story.MONEY + story.GET else 'C', False)]
        if low - story.MARK not in story.EDIT:
            text, sure = STORY.get(low - story.MARK, ('不明指令 %d' % (low - story.MARK), '?'))
            return [(None, text, None, sure, False)]
        label = {4: '對話', 6: '訊息', 90: '得到東西的訊息'}.get(low - story.MARK, '文字')
        return [(None, label, None if '\ufffd' in field.value else 'text', 'G' if low in (story.MARK + 4, story.MARK + 90) else 'C', False)]
    if isinstance(field.value, str):
        return [(None, {0xF000: '名字', 0xF001: '說明'}.get(low, '文字'), 'text' if low in (0xF000, 0xF001) else None, 'G' if low == 0xF000 else 'C', False)]
    values = field.value
    if low == 0x0001 and len(values) == 2:
        label, kind, sure = THING.get(values[0], ('不明 %d' % values[0], None, '?'))
        return [(1, label, kind, sure, False)]
    if low == 0x1001 and len(values) == 2:
        number = values[0]
        if number in PERSON:
            label, kind, sure = PERSON[number]
            if group(record) == 'level' and number not in (4, 5, 10, 11, 220) and number not in (17, 23):
                label = '增加：' + label
            return [(1, label, None if group(record) == 'level' and number in (17, 23) else kind, sure, False)]
        return [(1, '不明 %d' % number, None, '?', False)]
    if low == 0x2015 and len(values) == 2:
        return [(0, '傷害類型', 'kind', 'G' if values[0] in DAMAGE_SURE else 'C' if values[0] in DAMAGE else '?', False),
                (1, '加減 HP' if values[0] == 0 else '威力', 'num', 'G' if values[0] in DAMAGE_SURE else 'C', values[0] != 0)]
    if low == 0x200B and len(values) == 3:
        number = values[1]
        label = BASE.get(number) or (BASE[number + 3] + '（加成）' if number + 3 in BASE else '數值 %d' % number)
        fixed = abs(values[2]) < 0x7E000000      # otherwise the amount comes from a variable
        return [(2, '改變%s：%s' % (who(values[0]) or '某人', label), 'num' if fixed else None, 'C', False)]
    if low == 0x2001 and len(values) == 1:
        return [(0, '執行腳本', 'script', 'C', False)]
    if low == 0x2045 and len(values) == 2:
        return [(1, '學會法術', 'spell', 'C', False)]
    if low == 0x2014 and len(values) == 3:
        return [(1, '位置 %d：左右（x）' % values[0], 'num', 'C', False), (2, '位置 %d：上下（y）' % values[0], 'num', 'C', False)]
    if low == 0x2018 and len(values) == 3:
        return [(1, '第幾回合', 'num', 'C', False), (2, '那一回合執行的腳本', 'script', 'C', False)]
    if low == 0x2041 and len(values) == 2:
        fixed = abs(values[1]) < 0x7E000000
        if 800 <= values[0] < 0x7E000000:
            return [(0, '給或拿走的東西', 'thing', 'C', False), (1, '幾個（負的是拿走）', 'num' if fixed else None, 'C', False)]
        return [(1, '給或拿走的錢', 'num' if fixed else None, 'C', False)]
    if low == 0x2053 and len(values) == 2:
        return [(0, '靈葫：東西', 'thing', 'C', False), (1, '靈葫：點數', 'num', 'C', False)]
    if low == 0x204F and len(values) == 2:
        return [(0, '煉蠱皿：蠱卵', 'thing', 'C', False), (1, '煉蠱皿：變成', 'thing', 'C', False)]
    text, sure = COMMANDS.get(low, ('不明指令 %04X' % low, '?'))
    return [(None, text, None, sure, False)]
