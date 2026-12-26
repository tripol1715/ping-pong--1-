import math
import random

W = 800
H = 600
TOP = 60
pw = 20
ph = 100
px = 20
pspeed = 10
r = 10
BALLSPEED = 6
MAXSPEED = 14
WIN = 10
COUNT = 3
FPS = 60

p1 = 280
p2 = 280
s1 = 0
s2 = 0
bx = 400
by = 330
vx = 6
vy = 3
cd = 180
pause = 0
over = False
winner = None


def new_ball():
    global bx, by, vx, vy
    bx = W / 2
    by = (TOP + H) / 2
    vx = BALLSPEED * random.choice([-1, 1])
    vy = random.choice([-1, 1]) * random.uniform(2, 4)


def reset():
    global p1, p2, s1, s2, cd, pause, over, winner
    p1 = (TOP + H - ph) // 2
    p2 = (TOP + H - ph) // 2
    s1 = 0
    s2 = 0
    cd = COUNT * FPS
    pause = 0
    over = False
    winner = None
    new_ball()


def move(player, d):
    global p1, p2
    if player == 0:
        p1 = p1 + d * pspeed
        if p1 < TOP:
            p1 = TOP
        if p1 > H - ph:
            p1 = H - ph
    else:
        p2 = p2 + d * pspeed
        if p2 < TOP:
            p2 = TOP
        if p2 > H - ph:
            p2 = H - ph


def update():
    global bx, by, vx, vy, cd, pause, s1, s2, over, winner
    if over:
        return
    if cd > 0:
        cd = cd - 1
        return
    if pause > 0:
        pause = pause - 1
        return

    bx = bx + vx
    by = by + vy

    if by - r <= TOP:
        by = TOP + r
        vy = abs(vy)
    if by + r >= H:
        by = H - r
        vy = -abs(vy)

    if vx < 0 and bx > px and bx - r <= px + pw:
        if by >= p1 - r and by <= p1 + ph + r:
            off = (by - (p1 + ph / 2)) / (ph / 2)
            if off > 1:
                off = 1
            if off < -1:
                off = -1
            sp = math.hypot(vx, vy) * 1.05
            if sp > MAXSPEED:
                sp = MAXSPEED
            ang = off * math.pi / 4
            vx = sp * math.cos(ang)
            vy = sp * math.sin(ang)
            bx = px + pw + r

    if vx > 0 and bx < W - px and bx + r >= W - px - pw:
        if by >= p2 - r and by <= p2 + ph + r:
            off = (by - (p2 + ph / 2)) / (ph / 2)
            if off > 1:
                off = 1
            if off < -1:
                off = -1
            sp = math.hypot(vx, vy) * 1.05
            if sp > MAXSPEED:
                sp = MAXSPEED
            ang = off * math.pi / 4
            vx = -sp * math.cos(ang)
            vy = sp * math.sin(ang)
            bx = W - px - pw - r

    if bx + r < 0:
        s2 = s2 + 1
        new_ball()
        pause = 45
    elif bx - r > W:
        s1 = s1 + 1
        new_ball()
        pause = 45

    if s1 >= WIN:
        over = True
        winner = 0
    if s2 >= WIN:
        over = True
        winner = 1


def get_state():
    st = {}
    st["paddles"] = [p1, p2]
    st["ball"] = {"x": round(bx, 1), "y": round(by, 1)}
    st["scores"] = [s1, s2]
    st["countdown"] = math.ceil(cd / FPS)
    if over:
        st["winner"] = winner
    else:
        st["winner"] = None
    return st


reset()
