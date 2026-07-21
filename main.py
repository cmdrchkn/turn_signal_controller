# -- Import -- #
import board
from time import sleep, monotonic
import usb_hid
from adafruit_hid.keyboard import Keyboard
from adafruit_hid.keyboard_layout_us import KeyboardLayoutUS
from adafruit_hid.keycode import Keycode
from analogio import AnalogIn
from digitalio import DigitalInOut, Direction, Pull
from adafruit_debouncer import Debouncer


# -- Globals -- ##
SYSTEM_STATE = 'INIT'
TRACE = False
DEBUG = False
CRUISE_SWITCH_STATE = 'INIT'
CRUISE_SWITCH_LAST_STATE = CRUISE_SWITCH_STATE
CRUISE_SWITCH_LAST_STATE_TIME = monotonic()
CRUISE_SWITCH_STATE_FUNC = None

# - Keyboard Setup
KEYBOARD = Keyboard(usb_hid.devices)
keyboard_layout = KeyboardLayoutUS(KEYBOARD)


# -- Constants -- #
PIN_IN = Direction.INPUT
PIN_OUT = Direction.OUTPUT
PIN_PULL_UP = Pull.UP
PIN_PULL_DOWN = Pull.DOWN
DEBOUNCE_MS = 20
CRUISE_ON_THRESHOLD = 34000
CRUISE_PLUS_THRESHOLD = 49000
CRUISE_SET_MINUS_THRESHOLD = 56000
CRUISE_SET_MINUS_LONGPRESS_DELAY = 0.2
CRUISE_STATE_CHANGE_THRESHOLD = 1500
CRUISE_STATE_CHANGE_THRESHOLD_TIME = 0.5

# - Button Pins
LIGHTS_PARK_PIN      = board.GP22
LIGHTS_AUTO_PIN      = board.GP21
LIGHTS_ON_PIN        = board.GP20
TURN_LEFT_PIN        = board.GP19
TURN_RIGHT_PIN       = board.GP18
BRIGHTS_LOCK_ON_PIN  = board.GP17
BRIGHTS_LOCK_OFF_PIN = board.GP16
BRIGHTS_BLINK_PIN    = board.GP15
FOG_FRONT_PIN        = board.GP14
FOG_REAR_PIN         = board.GP13
CRUISE_PIN           = board.A2


# - Status LED
BOARD_LED = DigitalInOut(board.LED)
BOARD_LED.direction = PIN_OUT
BOARD_LED.value = 1  # default to On to show power state


# -- Classes -- #
class Button_or_Toggle:
    PIN: DigitalInOut

    def __init__(self, name, pin, pull, on_func, off_func, type='button'):
        self.name = name
        self.pin = pin
        self.pull = pull

        self.PIN = DigitalInOut(pin)
        self.PIN.direction = PIN_IN
        if self.pull:
            self.PIN.pull = self.pull
        self.debounced = Debouncer(self.PIN)

        self.state = self.PIN.value
        self.last_state = self.state
        self.on_func = on_func
        self.off_func = off_func

        if SYSTEM_STATE == 'INIT' and type == 'toggle':
            self.init()

    def check(self):
        self.debounced.update()
        if TRACE:
            print('TRACE: {} state={}'.format(self.name, self.PIN.value))
        
        if self.debounced.fell:
            self.last_state = self.state
            self.state = False
            if DEBUG:
                print('DEBUG: {} state={}'.format(self.name, self.state))
        
            self.on_func()
            return True
        
        if self.debounced.rose:
            self.last_state = self.state
            self.state = True
            if DEBUG:
                print('DEBUG: {} state={}'.format(self.name, self.state))
        
            self.off_func()
            return False
    
    def init(self):
        self.check()


# -- Functions -- #
def noop():
    return

def fog_rear_on():
    global KEYBOARD
    KEYBOARD.send(Keycode.NINE)
    print('fog_rear_on')
    return

def fog_front_on():
    global KEYBOARD
    KEYBOARD.send(Keycode.F)
    print('fog_front_on')
    return

def lights_on():
    global KEYBOARD
    KEYBOARD.send(Keycode.L)
    print('lights_on')
    return

def lights_off():
    global KEYBOARD
    KEYBOARD.send(Keycode.L)
    print('lights_off')
    return

def lights_auto_on():
    print('lights_auto_on')
    return

def lights_park_on():
    print('lights_park_on')
    return

def lights_park_off():
    print('lights_park_off')
    return

def turn_left_toggle():
    global KEYBOARD
    KEYBOARD.send(Keycode.LEFT_BRACKET)
    print('turn_left_toggle')
    return

def turn_right_toggle():
    global KEYBOARD
    KEYBOARD.send(Keycode.RIGHT_BRACKET)
    print('turn_right_toggle')
    return

def brights_on():
    global KEYBOARD
    KEYBOARD.send(Keycode.K)
    print('brights_lock_on')
    return

def brights_off():
    global KEYBOARD
    KEYBOARD.send(Keycode.K)
    print('brights_lock_off')
    return

def cruise_on():
    global KEYBOARD
    KEYBOARD.send(Keycode.C)
    print('cruise_on')
    return

def cruise_off():
    global KEYBOARD
    KEYBOARD.send(Keycode.C)
    print('cruise_off')
    return

def cruise_set():
    global KEYBOARD
    KEYBOARD.send(Keycode.C)
    print('cruise_set')
    return

def cruise_plus():
    global KEYBOARD
    KEYBOARD.send(Keycode.UP_ARROW)
    print('cruise_plus')
    return

def cruise_minus():
    global KEYBOARD
    KEYBOARD.send(Keycode.DOWN_ARROW)
    print('cruise_minus')
    return

def check_cruise(cruise_state, check_longpress=False):
    global CRUISE_SWITCH_STATE, CRUISE_SWITCH_LAST_STATE, CRUISE_SWITCH_STATE_FUNC, CRUISE_SWITCH_LAST_STATE_TIME
    CRUISE_SWITCH_LAST_STATE = CRUISE_SWITCH_STATE
    adc_value = cruise_state.value

    # print("adc_value: {}".format(adc_value))

    if check_longpress:
        if adc_value > CRUISE_SET_MINUS_THRESHOLD:
            CRUISE_SWITCH_STATE = 'SET'
            CRUISE_SWITCH_STATE_FUNC = cruise_set
        else:
            CRUISE_SWITCH_STATE = 'MINUS'
            CRUISE_SWITCH_STATE_FUNC = cruise_minus
    else:
        if adc_value < CRUISE_ON_THRESHOLD:
            CRUISE_SWITCH_STATE = 'OFF'
            CRUISE_SWITCH_STATE_FUNC = cruise_off
        elif adc_value > CRUISE_ON_THRESHOLD and adc_value < CRUISE_PLUS_THRESHOLD:
            CRUISE_SWITCH_STATE = 'ON'
            CRUISE_SWITCH_STATE_FUNC = cruise_on
        elif adc_value > CRUISE_PLUS_THRESHOLD and adc_value < CRUISE_SET_MINUS_THRESHOLD:
            CRUISE_SWITCH_STATE = 'PLUS'
            CRUISE_SWITCH_STATE_FUNC = cruise_plus
        elif adc_value > CRUISE_SET_MINUS_THRESHOLD:
            sleep(CRUISE_SET_MINUS_LONGPRESS_DELAY)
            check_cruise(cruise_state, check_longpress=True)
        else:
            print('ERROR: unhandled cruise_state.value={}'.format(adc_value))

    if CRUISE_SWITCH_STATE_FUNC and\
           (CRUISE_SWITCH_STATE != CRUISE_SWITCH_LAST_STATE) and\
           ((monotonic() - CRUISE_SWITCH_LAST_STATE_TIME) > CRUISE_STATE_CHANGE_THRESHOLD_TIME):
        CRUISE_SWITCH_LAST_STATE_TIME = monotonic()

        if CRUISE_SWITCH_LAST_STATE == 'SET' and CRUISE_SWITCH_STATE == 'MINUS':
            return
        if CRUISE_SWITCH_LAST_STATE == 'PLUS' and CRUISE_SWITCH_STATE == 'ON':
            return
        
        CRUISE_SWITCH_STATE_FUNC()
    return


# -- Handlers -- #
BUTTONS_AND_SWITCHES = [
    # fog toggle
    Button_or_Toggle('fog_front',        FOG_FRONT_PIN,        PIN_PULL_UP, fog_front_on,      noop,              type='button'),
    Button_or_Toggle('fog_rear',         FOG_REAR_PIN,         PIN_PULL_UP, fog_rear_on,       noop,              type='button'),
    
    # lights wheel
    Button_or_Toggle('lights_on',        LIGHTS_ON_PIN,        PIN_PULL_UP, lights_on,         lights_off,        type='toggle'),
    Button_or_Toggle('lights_auto',      LIGHTS_AUTO_PIN,      PIN_PULL_UP, lights_auto_on,    noop,              type='toggle'),
    Button_or_Toggle('lights_park',      LIGHTS_PARK_PIN,      PIN_PULL_UP, lights_park_on,    lights_park_off,   type='toggle'),

    # turn signal
    Button_or_Toggle('turn_left',        TURN_LEFT_PIN,        PIN_PULL_UP, turn_left_toggle,  turn_left_toggle,  type='toggle'),
    Button_or_Toggle('turn_right',       TURN_RIGHT_PIN,       PIN_PULL_UP, turn_right_toggle, turn_right_toggle, type='toggle'),
    
    # brights
    Button_or_Toggle('brights_lock_on',  BRIGHTS_LOCK_ON_PIN,  PIN_PULL_UP, brights_on,        noop,              type='toggle'),
    Button_or_Toggle('brights_lock_off', BRIGHTS_LOCK_OFF_PIN, PIN_PULL_UP, brights_off,       noop,              type='toggle'),
    Button_or_Toggle('brights_blink',    BRIGHTS_BLINK_PIN,    PIN_PULL_UP, brights_on,        brights_off,       type='button'),
]
cruise_state = AnalogIn(CRUISE_PIN)


# -- Main Loop -- #
print('Starting...')
while True:

    # Get State of all buttons and switches
    for toggle in BUTTONS_AND_SWITCHES:
        _ = toggle.check()

    # check cruise state
    check_cruise(cruise_state)
    
    if SYSTEM_STATE == 'init':
        SYSTEM_STATE = 'POST_FIRST_CHECK'
