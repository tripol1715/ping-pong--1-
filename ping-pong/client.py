import pygame
import socket
import json
import sys
import time
import threading
import game

pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Пінг-Понг")
clock = pygame.time.Clock()

f1 = pygame.font.Font(None, 170)
f2 = pygame.font.Font(None, 48)
f3 = pygame.font.Font(None, 40)
f4 = pygame.font.Font(None, 26)
f5 = pygame.font.Font(None, 22)

white = (255, 255, 255)
black = (0, 0, 0)
gray = (120, 120, 120)
lgray = (225, 225, 225)

fade = pygame.Surface((800, 600), pygame.SRCALPHA)
fade.fill((255, 255, 255, 215))

host = "localhost"
if len(sys.argv) > 1:
    host = sys.argv[1]

sock = None
my_id = None
state = None
lost = False
session = 0
srv = ""

kw = pygame.KSCAN_W
ks = pygame.KSCAN_S
ku = pygame.KSCAN_UP
kd = pygame.KSCAN_DOWN
enter_keys = [pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER]


def text(t, f, x, y, c=black):
    img = f.render(t, True, c)
    screen.blit(img, img.get_rect(center=(x, y)))


def get_addr(t):
    t = t.strip()
    if t == "":
        return "localhost", 8080
    if ":" in t:
        h, p = t.rsplit(":", 1)
        if p.isdigit() and h != "":
            return h, int(p)
    return t, 8080


def recv(ms, h, p):
    global sock, my_id, state, lost
    s = None
    while ms == session:
        try:
            s = socket.create_connection((h, p), timeout=3)
            break
        except OSError:
            time.sleep(0.5)
    if s is None:
        return
    if ms != session:
        s.close()
        return
    s.settimeout(None)
    sock = s
    buf = ""
    try:
        while True:
            data = s.recv(4096)
            if not data:
                break
            buf = buf + data.decode()
            while "\n" in buf:
                line, buf = buf.split("\n", 1)
                line = line.strip()
                if line == "":
                    continue
                if ms != session:
                    return
                if my_id is None:
                    my_id = int(line)
                else:
                    state = json.loads(line)
    except (OSError, ValueError):
        pass
    if ms == session:
        lost = True


def stop():
    global session, sock, my_id, state, lost
    session = session + 1
    if sock is not None:
        try:
            sock.close()
        except OSError:
            pass
    sock = None
    my_id = None
    state = None
    lost = False


def start(t):
    global srv
    stop()
    h, p = get_addr(t)
    srv = h + ":" + str(p)
    th = threading.Thread(target=recv, args=(session, h, p), daemon=True)
    th.start()


def send(cmd):
    global lost
    if sock is not None and not lost:
        try:
            sock.sendall((cmd + "\n").encode())
        except OSError:
            lost = True


def draw_field(st, t1, t2):
    screen.fill(white)
    pygame.draw.rect(screen, black, (0, 57, 800, 3))
    for y in range(70, 590, 28):
        pygame.draw.rect(screen, lgray, (398, y, 4, 16))

    left = pygame.Rect(20, st["paddles"][0], 20, 100)
    right = pygame.Rect(760, st["paddles"][1], 20, 100)
    pygame.draw.rect(screen, white, left)
    pygame.draw.rect(screen, black, left, 3)
    pygame.draw.rect(screen, white, right)
    pygame.draw.rect(screen, black, right, 3)

    pygame.draw.circle(screen, black, (int(st["ball"]["x"]), int(st["ball"]["y"])), 10)

    if st["countdown"] == 0:
        text(str(st["scores"][0]) + " : " + str(st["scores"][1]), f3, 400, 30)
    text(t1, f4, 110, 30)
    text(t2, f4, 680, 30)


def draw_result(title, sub, hint):
    screen.blit(fade, (0, 0))
    text(title, f3, 400, 250)
    if sub != "":
        text(sub, f4, 400, 300, gray)
    text(hint, f4, 400, 370)
    text("Esc — вийти в меню", f5, 400, 420, gray)


def draw_message(a, b, c):
    screen.fill(white)
    text(a, f3, 400, 290)
    if b != "":
        text(b, f4, 400, 335, gray)
    if c != "":
        text(c, f4, 400, 365, gray)


def draw_count(n, hint):
    screen.blit(fade, (0, 0))
    text(str(n), f1, 400, 300)
    text(hint, f4, 400, 400, gray)


b1 = pygame.Rect(200, 210, 400, 64)
b2 = pygame.Rect(200, 295, 400, 64)

scene = "menu"
menu_i = 0
address = host
frames = 0
held = set()


def pick(i):
    global scene
    if i == 0:
        game.reset()
        scene = "local"
    else:
        scene = "address"


def to_menu():
    global scene
    stop()
    scene = "menu"


while True:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if e.type == pygame.WINDOWFOCUSLOST:
            held.clear()

        if e.type == pygame.KEYUP:
            held.discard(e.scancode)

        if scene == "menu" and e.type == pygame.MOUSEMOTION:
            if b1.collidepoint(e.pos):
                menu_i = 0
            if b2.collidepoint(e.pos):
                menu_i = 1

        if scene == "menu" and e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            if b1.collidepoint(e.pos):
                pick(0)
            elif b2.collidepoint(e.pos):
                pick(1)

        if e.type == pygame.KEYDOWN:
            held.add(e.scancode)
            sc = e.scancode

            if scene == "menu":
                if sc == ku or sc == kw:
                    menu_i = (menu_i - 1) % 2
                elif sc == kd or sc == ks:
                    menu_i = (menu_i + 1) % 2
                elif e.key in enter_keys:
                    pick(menu_i)
                elif e.key == pygame.K_1:
                    pick(0)
                elif e.key == pygame.K_2:
                    pick(1)
                elif e.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

            elif scene == "address":
                if e.key == pygame.K_ESCAPE:
                    scene = "menu"
                elif e.key == pygame.K_RETURN or e.key == pygame.K_KP_ENTER:
                    start(address)
                    scene = "online"
                elif e.key == pygame.K_BACKSPACE:
                    address = address[:-1]
                elif e.unicode != "" and e.unicode.isprintable() and not e.unicode.isspace():
                    if len(address) < 40:
                        address = address + e.unicode

            elif scene == "online":
                if e.key == pygame.K_ESCAPE:
                    to_menu()
                elif e.key in enter_keys:
                    if lost:
                        start(srv)
                    elif state is not None and state["winner"] is not None:
                        send("RESTART")

            elif scene == "local":
                if e.key == pygame.K_ESCAPE:
                    to_menu()
                elif e.key in enter_keys and game.over:
                    game.reset()

    if scene == "menu":
        screen.fill(white)
        text("ПІНГ-ПОНГ", f2, 400, 110)
        text("Обери режим гри", f5, 400, 165, gray)

        if menu_i == 0:
            pygame.draw.rect(screen, lgray, b1)
            pygame.draw.rect(screen, black, b1, 3)
            pygame.draw.rect(screen, white, b2)
            pygame.draw.rect(screen, black, b2, 1)
        else:
            pygame.draw.rect(screen, white, b1)
            pygame.draw.rect(screen, black, b1, 1)
            pygame.draw.rect(screen, lgray, b2)
            pygame.draw.rect(screen, black, b2, 3)

        text("1.  Грати вдвох на одному компютері", f4, 400, 233)
        text("лівий гравець w і s, правий стрілки", f5, 400, 258, gray)
        text("2.  Грати по мережі", f4, 400, 318)
        text("З другом через локальну мережу або інтернет", f5, 400, 343, gray)
        text("w / s або стрілками — вибір,  Enter — почати,  Esc — вихід", f5, 400, 570, gray)

    elif scene == "address":
        screen.fill(white)
        text("Гра по мережі", f2, 400, 140)
        text("Адреса сервера:", f4, 400, 230)
        box = pygame.Rect(200, 260, 400, 44)
        pygame.draw.rect(screen, black, box, 2)
        cur = ""
        if (frames // 30) % 2 == 0:
            cur = "|"
        text(address + cur, f4, 400, 282)
        text("Якщо сервер на цьому ж комп'ютері — залиш localhost.", f5, 400, 340, gray)
        text("Інакше введи IP комп'ютера, де запущено server.py", f5, 400, 362, gray)
        text("Enter — підключитись,  Esc — назад", f4, 400, 450)

    elif scene == "local":
        if not game.over:
            if kw in held:
                game.move(0, -1)
            elif ks in held:
                game.move(0, 1)
            if ku in held:
                game.move(1, -1)
            elif kd in held:
                game.move(1, 1)
        game.update()
        st = game.get_state()

        draw_field(st, "ігрок 1 (W/S)", "ігрок 2 (стрілки)")
        if st["countdown"] > 0:
            draw_count(st["countdown"], "Гравець 1: W / S        цгрок 2: стрілки вгору / вниз")
        elif st["winner"] is not None:
            draw_result("Переміг ігрок " + str(st["winner"] + 1) + "!",
                        "Рахунок " + str(st["scores"][0]) + " : " + str(st["scores"][1]),
                        "ПРОБІЛ — зіграти ще раз")

    elif scene == "online":
        if state is None:
            if lost:
                draw_message("З'єднання втрачено", "ПРОБІЛ — підключитись знову", "Esc — вийти в меню")
            elif sock is None:
                draw_message("Підключення до сервера...", srv, "Esc — скасувати")
            else:
                draw_message("Очікування другого гравця...", "", "Esc — вийти в меню")
        else:
            if my_id == 0:
                draw_field(state, "ТИ", "СУПЕРНИК")
            else:
                draw_field(state, "СУПЕРНИК", "ТИ")

            if state["countdown"] > 0:
                draw_count(state["countdown"], "W / S або стрілки — керування")
            elif state["winner"] is not None:
                if lost:
                    hint = "ПРОБІЛ — підключитись знову"
                elif state["rematch"][my_id]:
                    hint = "Чекаємо суперника..."
                elif state["rematch"][1 - my_id]:
                    hint = "Суперник готовий! ПРОБІЛ — реванш"
                else:
                    hint = "ПРОБІЛ — реванш"
                sub = "Рахунок " + str(state["scores"][0]) + " : " + str(state["scores"][1])
                if state["winner"] == my_id:
                    if lost:
                        sub = "Суперник вийшов з гри"
                    draw_result("Ти переміг!", sub, hint)
                else:
                    draw_result("Пощастить наступного разу!", sub, hint)
            elif lost:
                draw_result("З'єднання втрачено", "", "ПРОБІЛ — підключитись знову")

            if state["winner"] is None and not lost:
                if kw in held or ku in held:
                    send("UP")
                elif ks in held or kd in held:
                    send("DOWN")

    pygame.display.update()
    clock.tick(60)
    frames = frames + 1
