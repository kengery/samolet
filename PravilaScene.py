import Class
import pygame
import Figyrs
from Image import Image

# Слайд «правила симулятора»: что должен игрок и как самолёты двигаются сами.
class PravilaScene(Class.Scene):
    # Создаёт фон, выход в меню и два блока текста.
    def __init__(self, gameEngine, display):
        super().__init__(gameEngine)
        self.display = display  # окно pygame
        self.fon_planer = Image(0, 0, gameEngine.screenx, gameEngine.screeny * 0.95, display, 'image\\fon_planer.jpg')  # фон меню
        self.button_exit = Image(gameEngine.screenx * 0.902, 0, gameEngine.screenx * 0.1, gameEngine.screeny * 0.09, display, 'image\\bsxod.PNG')  # назад в главное меню
        self.sdvig = 0  # на сколько пикселей текст уехал вверх
        self.shag_kolesa = 48  # пикселей за один щелчок колеса
        self.krai = 50  # отступ текста от края плашки
        self.verh_plaski = int(gameEngine.screeny * 0.13)  # верх прокручиваемой плашки
        self.niz_plaski = gameEngine.screeny - 28  # низ прокручиваемой плашки
        self.levo_plaski = 36  # левый край плашки
        self.pravo_plaski = gameEngine.screenx - 36  # правый край плашки
        self.cvet_pravila = (0, 210, 220)  # бирюза, как рамка поля
        self.cvet_dvig = (230, 160, 40)  # янтарь, как предупреждение о сближении
        self.cvet_teksta = (226, 234, 238)  # обычный текст на тёмной плашке
        self.stroki = []  # готовые строки: роль, текст, цвет, размер, шаг
        self.vysota = 0  # полная высота списка строк
        self.__sobrat_stroki()

    # Собирает два блока и режет абзацы по ширине плашки.
    def __sobrat_stroki(self):
        kuski = [
            ("pravila", "Правила"),
            ("tekst", "Здесь написано, что нужно сделать и чем кончается рейс."),
            ("tekst", "Ты диспетчер. Самолёты летят сами. Ты выбираешь свой рейс и говоришь ему курс, скорость, высоту или дорогу."),
            ("tekst", "Свой рейс без проёма должен сесть в аэропорт. Если у рейса свой проём на рамке, успех — пройти именно в него. В аэропорт такой рейс не садится."),
            ("tekst", "Сесть можно с любой стороны полосы, если высота от 600 до 900 метров и скорость уже самая маленькая. Иначе аэропорт не принимает."),
            ("tekst", "Два борта разбиваются, если они близко на карте и высота отличается меньше чем на 305 метров."),
            ("tekst", "Свои в одном слое ближе 100 пикселей — это нарушение. Оба ещё летят. В баллы добавляется 200 за первый раз, когда пара стала слишком близкой. Пока они близко, ромб и табличка жёлтые. Если через 8 секунд прямой полёт сведёт их так же близко — это только предупреждение, без баллов."),
            ("tekst", "Вылет за рамку мимо своего проёма — потеря. Пустой бак — потеря. Тёмная запретная зона — сразу потеря. Топливо там отдельно не жжётся."),
            ("tekst", "Янтарный квадрат — турбулентность. Самолёт не теряется: его сносит и роняет высоту. Когда он выровнялся и всё ещё внутри, топливо тратится вдвое быстрее. На старте виден один доклад. Остальные квадраты появляются, когда самолёт туда зайдёт."),
            ("tekst", "Чужие борты летят мимо. Их нельзя выбрать. Столкновение, посадка, зоны, интервал и баллы их не считают."),
            ("tekst", "Баллы — это расход. Считается сожжённое топливо у тех, кто сел, ушёл в проём или ещё летит. За разбитых и потерянных берётся полный бак. За каждое новое нарушение интервала добавляется 200. Меньше баллов — лучше. Итог висит на экране, пока не выйдешь в меню."),
            ("tekst", "Карты 1–4 кончаются, когда у каждого своего есть исход. В реальном режиме нужно закрыть 20 заданий: сел, ушёл в проём или разбился. Потерянный в эти 20 не входит. Живых своих одновременно не больше пяти."),
            ("pust", ""),
            ("dvig", "Как двигается симулятор"),
            ("tekst", "Здесь написано, что игра делает сама каждый кадр. Это не запреты, а устройство полёта."),
            ("tekst", "Кадр примерно 10 раз в секунду. Число скорости 2 на табличке показано как 800 километров в час. За кадр самолёт сдвигается на один пиксель. Курс 0 смотрит вправо. Поворот влево увеличивает градусы."),
            ("tekst", "Пока включён автопилот, нос сам доворачивает к цели не больше чем на полградуса за кадр. Цель — аэропорт или середина своего проёма."),
            ("tekst", "Кнопки «влево» и «вправо» поворачивают на 15 градусов раз в секунду. Они стирают точки маршрута и выключают автопилот: дальше борт летит прямо. Кнопка «Маршрут» снова ведёт к цели."),
            ("tekst", "Кнопка «Курс» задаёт градусы от 0 до 359 и доворачивает шагами по 15 градусов два раза в секунду. Кнопка «Скорость» сразу ставит километры в час с таблички. «Быстрее» и «медленнее» меняют скорость на 0,8 за четыре маленьких шага. Пока одна такая команда не кончилась, новая не принимается."),
            ("tekst", "Высота идёт к заданной на 2 метра за кадр. Ближе 400 пикселей к аэропорту и выше 900 метров свой рейс без проёма снижается на 10 метров за кадр. Ближе 75 пикселей скорость сама падает до самой маленькой. Над полосой, пока сесть нельзя, он кружит вокруг аэропорта. Второй такой борт уходит в сторону на 4 секунды и набирает до 1200 метров, потом снова летит к своей цели."),
            ("tekst", "Кнопка «Ожидание» водит выбранного по овалу сбоку от аэропорта. Ожидание кончается, если нажать «Маршрут», повернуть, задать курс или записать точки маршрута."),
            ("tekst", "Кнопка «Изменить маршрут»: левый клик ставит точку, правый клик записывает. До точки нос доворачивает на 1 градус за кадр. После последней точки самолёт снова идёт к своей цели."),
            ("tekst", "Своих слегка сносит встречный ветер полосы. В турбулентности полторы секунды самолёт сносит в сторону зоны, и высота падает на 9 метров в секунду. Потом короткий снос назад, и за одну секунду высота возвращается."),
            ("tekst", "Голос: удерживай пробел и говори. Фразы «Рейс 3 курс 270» и «Рейс 3 скорость 350» берут число как сказано. Старые фразы про поворот и про «больше» или «меньше» делят число на 100."),
            ("tekst", "На поле свой борт — ромб. Над ним формуляр: высота, курс носа и скорость. Слева табличка этого рейса. Линия пути короткая. Если заданы точки маршрута, линия показывает весь путь до полосы или до рамки."),
        ]
        shirina = self.pravo_plaski - self.levo_plaski - self.krai * 2  # сколько пикселей можно занять текстом
        y = 8  # высота уже собранных строк
        for n in range(0, len(kuski)):
            rol = kuski[n][0]  # тип строки: pravila, tekst, dvig, pust
            text = kuski[n][1]  # текст абзаца
            if rol == "pust":
                self.stroki.append(("pust", "", self.cvet_teksta, 0, 36))
                y += 36
                continue
            if rol == "pravila":
                cvet = self.cvet_pravila
                razmer = 40
            elif rol == "dvig":
                cvet = self.cvet_dvig
                razmer = 40
            else:
                cvet = self.cvet_teksta
                razmer = 26
            chast = self.__rezat(text, razmer, shirina)  # строки одного абзаца
            shag = razmer + 12  # расстояние между строками
            for stroka in chast:
                self.stroki.append((rol, stroka, cvet, razmer, shag))
                y += shag
            y += 14
            self.stroki.append(("pust", "", cvet, 0, 14))
        self.vysota = y  # полная высота текста

    # Режет абзац на строки, которые влезают в ширину плашки.
    def __rezat(self, text, razmer, shirina):
        # font.SysFont — шрифт из Windows по имени, razmer в пикселях; нужен, чтобы мерить ширину строки
        shrift = pygame.font.SysFont('Angeme', razmer)
        # split() — режет строку по пробелам, получается список слов для переноса по ширине
        slova = text.split()
        gotovo = []  # уже нарезанные строки
        tek = ""  # строка, которую сейчас набираем
        for slovo in slova:
            proba = slovo if tek == "" else tek + " " + slovo
            if shrift.size(proba)[0] <= shirina:
                tek = proba
            else:
                if tek != "":
                    gotovo.append(tek)
                tek = slovo
        if tek != "":
            gotovo.append(tek)
        return gotovo

    # Сдвигает текст колесом и не даёт уехать за начало и конец.
    def __krutit(self, shag):
        self.sdvig += shag
        vysota_okna = self.niz_plaski - self.verh_plaski - 16  # сколько текста видно сразу
        kray = self.vysota - vysota_okna + 28  # самый большой сдвиг, с запасом под последнюю строку
        if kray < 0:
            kray = 0
        if self.sdvig < 0:
            self.sdvig = 0
        if self.sdvig > kray:
            self.sdvig = kray

    # Выход возвращает в меню, колесо листает текст.
    def handle_events(self, events):
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_x, mouse_y = pygame.mouse.get_pos()  # координаты курсора
                if self.button_exit.click(mouse_x, mouse_y):
                    self.sdvig = 0
                    self.gameEngine.change_scene("menu")
            if event.type == pygame.MOUSEWHEEL:
                self.__krutit(-event.y * self.shag_kolesa)

    # На слайде правил логики кадра нет.
    def update(self):
        return

    # Рисует фон, заголовок и прокручиваемые блоки.
    def render(self):
        self.fon_planer.render()
        self.button_exit.render()
        Figyrs.print_text(self.display, self.gameEngine.screenx * 0.46, self.gameEngine.screeny * 0.045, 54, (255, 255, 255), "правила симулятора")
        Figyrs.print_text(self.display, self.gameEngine.screenx * 0.46, self.gameEngine.screeny * 0.095, 24, (220, 230, 230), "колесо мыши листает текст")
        shirina = self.pravo_plaski - self.levo_plaski  # ширина плашки
        vysota = self.niz_plaski - self.verh_plaski  # высота плашки
        plashka = pygame.Surface((shirina, vysota), pygame.SRCALPHA)  # тёмная подложка текста
        plashka.fill((10, 28, 46, 230))
        self.display.blit(plashka, (self.levo_plaski, self.verh_plaski))
        pygame.draw.rect(self.display, self.cvet_pravila, (self.levo_plaski, self.verh_plaski, shirina, vysota), 2)
        oblast = pygame.Rect(self.levo_plaski + 8, self.verh_plaski + 8, shirina - 16, vysota - 16)  # где можно рисовать строки
        bylo = self.display.get_clip()  # прежняя обрезка окна
        self.display.set_clip(oblast)
        y = self.verh_plaski + 20 - self.sdvig  # верх текущей строки
        x = self.levo_plaski + self.krai  # левый край строки
        for rol, text, cvet, razmer, shag in self.stroki:
            if rol != "pust" and y + shag > oblast.top and y < oblast.bottom:
                Figyrs.print_text_left(self.display, x, y + shag / 2, razmer, cvet, text)
            y += shag
        self.display.set_clip(bylo)
