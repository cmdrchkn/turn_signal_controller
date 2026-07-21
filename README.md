# Turn Signal Controller

Connects a real vehicle turn signal stalk to a Raspberry Pi Pico for use in games like American Truck Simulator. Uses HID to show up as a keyboard to operate turn signals, lights, and cruise-control. I've also included the basic mounting block I modeled to attach it to my [racing wheel stand](https://www.amazon.com/dp/B0C7VQ8P8M).

![turn signal controller](https://github.com/cmdrchkn/turn_signal_controller/blob/main/Turn%20Signal%20Controller.png)

Parts:
- Raspberry Pi Pico
- 2004-2007 Cadillac CTS turn signal stalk (I used [this one](https://www.amazon.com/dp/B0F29CPYFR) from Nilight)
- Jumper wires
- (Optional) Prototyping PCB for laying out parts

Libraries:
- CircuitPython 10.2.0
- adafruit_hid 6.1.8
- adafruit_debouncer 2.0.13
- adafruit_ticks 1.1.5

