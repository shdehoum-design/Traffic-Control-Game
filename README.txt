Traffic Hero - Refactored OOP Structure

Run:
    python main.py

Files:
    main.py                  Starts the game.
    game.py                  Main game loop and state controller.
    car.py                   Car class, movement, drawing, and roundabout path logic.
    traffic_light.py         TrafficLight class for Level 1.
    settings.py              Global constants.

Folders:
    levels/
        level_one.py          Traffic-light intersection logic and drawing.
        level_two.py          Roundabout gate control logic and drawing.
        level_three.py        One-lane bridge logic and drawing.

    managers/
        stage_manager.py      Stage time/speed/car-count settings.
        sound_manager.py      Background music and crash sound.
        ui_manager.py         Menus, HUD, win/game-over screens.

    assets/
        images/               Put background.png here.
        sounds/               Put crash.mp3 and background.mp3 here.
