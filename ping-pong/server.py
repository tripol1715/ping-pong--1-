import socket
import json
import threading
import time
import game

PORT = 8080

clients = [None, None]
connected = [False, False]
rematch = [False, False]
lock = threading.Lock()


def send_all():
    st = game.get_state()
    st["rematch"] = rematch
    t = json.dumps(st) + "\n"
    for c in clients:
        if c is not None:
            try:
                c.sendall(t.encode())
            except OSError:
                pass


def client_thread(player, conn):
    buf = ""
    try:
        while True:
            data = conn.recv(256)
            if not data:
                break
            buf = buf + data.decode(errors="ignore")
            while "\n" in buf:
                cmd, buf = buf.split("\n", 1)
                cmd = cmd.strip()
                with lock:
                    if game.over:
                        if cmd == "RESTART":
                            rematch[player] = True
                            send_all()
                    elif cmd == "UP":
                        game.move(player, -1)
                    elif cmd == "DOWN":
                        game.move(player, 1)
    except OSError:
        pass

    with lock:
        if clients[player] is conn:
            connected[player] = False
            if not game.over:
                game.over = True
                game.winner = 1 - player
                print("Гравець", player, "вийшов")
                send_all()


def play():
    while True:
        with lock:
            if game.over or not (connected[0] and connected[1]):
                break
            game.update()
            send_all()
        time.sleep(1 / 60)


def wait_players(server):
    for i in range(2):
        print("Чекаємо гравця", i)
        conn, addr = server.accept()
        conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        with lock:
            clients[i] = conn
            connected[i] = True
        conn.sendall((str(i) + "\n").encode())
        print("Гравець", i, "підключився")
        t = threading.Thread(target=client_thread, args=(i, conn), daemon=True)
        t.start()


def close_all():
    time.sleep(0.5)
    with lock:
        old = [clients[0], clients[1]]
        clients[0] = None
        clients[1] = None
        connected[0] = False
        connected[1] = False
    for c in old:
        if c is not None:
            try:
                c.close()
            except OSError:
                pass


def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("0.0.0.0", PORT))
    server.listen(2)
    print("Сервер запущено, порт", PORT)

    while True:
        wait_players(server)
        while connected[0] and connected[1]:
            with lock:
                game.reset()
                rematch[0] = False
                rematch[1] = False
            play()
            if game.winner is not None:
                print("Переміг гравець", game.winner, "рахунок", game.s1, ":", game.s2)
            while connected[0] and connected[1] and not (rematch[0] and rematch[1]):
                time.sleep(0.1)
        close_all()


try:
    main()
except KeyboardInterrupt:
    print("Сервер зупинено")
