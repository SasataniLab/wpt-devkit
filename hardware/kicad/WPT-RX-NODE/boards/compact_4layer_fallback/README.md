# compact, 4 layers: fallback only, NOT FOR ORDERING

21 x 63 mm, 4 layers. Unrouted 0 and no clearance violations, but not finished (dangling stubs left, no DRC 0, no
outputs) and not reviewed.

Kept as a fallback while the compact board is redone on 6 layers. Its fault: 173 mm of signal on In1 (SDA 50,
REJECT 31, EN_G_MON 30, XIAO_BAT 28, GAUGE_ALRT 23, CHG_CE 12 mm), which cuts the In1 GND plane into 6 islands,
among them the area under the XIAO and the one under the charger U2.

How it was made: tools/make_board.py compact (run c11, best try: 9 open), then
- tools/add_route.py (Freerouting with every existing track held fixed; IN1=1 with IN1_NETS lets the named nets use In1;
  UNLOCK_BOX frees the tracks inside the given boxes),
- tools/relocate.py for R37 (onto the USB_FAULT track), C11 (on F over R15), TP9 and TP10,
- hand vias: XIAO_BAT at (10.82, 4.35) beside the XIAO's BAT pad, GAUGE_ALRT at (14.0, 17.6) beside U3 pin 5,
- tools/drop_drc_items.py to drop tracks that DRC flagged after the hand vias, then add_route.py again.
