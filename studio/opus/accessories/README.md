# Zubehör-Kompatibilität MT-09 2024

Automatisch erzeugt von `src/accessory_map.py` aus `data/components.json`, `data/mount_points.json` sowie `accessories.js` und `fit.js` der Website (nur gelesen). Nicht von Hand bearbeiten; nach jedem `build.py` neu erzeugen.

Website: 41 Slots, 133 Artikel, 115 sichtbare Varianten. Modell: 18 Slots mit Serienteil, 153 Ankerpunkte.

Koordinaten: Bike-Rahmen mm: x vorwärts, y oben, z rechts, Ursprung Boden zwischen den Achsen; accessories.js: x+715 (Ursprung unter der Hinterachse). Ankerpunkte: lokale +Y = Achse (Schraubrichtung bzw. Flächennormale), lokale +X = Vorwärtsrichtung; Werte in `data/mount_points.json`.

Feste Gruppen für die Tieferlegung (accessories.js): frontWheel, rearWheel, rearAxle, frontAxle, stock_rearDisc; im Modell vorhanden: frontWheel, rearWheel, rearAxle, frontAxle, stock_rearDisc.

| Slot | Artikel | Varianten | Serienteil (Objekte / Dreiecke) | Blendet aus | Ankerpunkte | Hinweise |
|---|---:|---:|---|:-:|---:|---|
| bellyPan | 4 | 4 | – | nein | 2 | ergänzt das Serienmodell, kein Serienteil auszublenden |
| chain | 5 | 5 | `stock_chain` (118 / 138'408) | ja | 5 | ok |
| crashBar | 4 | 4 | – | nein | 2 | ergänzt das Serienmodell, kein Serienteil auszublenden |
| dayLight | 1 | 1 | – | nein | 2 | ergänzt das Serienmodell, kein Serienteil auszublenden |
| drainPlug | 2 | 2 | – | nein | 1 | ergänzt das Serienmodell, kein Serienteil auszublenden |
| engineCover | 0 | 0 | – | nein | 2 | Slot nicht in accessories.js (neu im Modell) |
| engineGuard | 1 | 1 | – | nein | 2 | ergänzt das Serienmodell, kein Serienteil auszublenden |
| exhaust | 9 | 9 | `stock_exhaust` (71 / 269'960) | ja | 7 | ok |
| forkSeal | 1 | 1 | – | nein | 2 | ergänzt das Serienmodell, kein Serienteil auszublenden |
| frameSlider | 3 | 3 | – | nein | 10 | ergänzt das Serienmodell, kein Serienteil auszublenden |
| frontCaliper | 0 | 0 | – | nein | 8 | Slot nicht in accessories.js (neu im Modell) |
| frontDisc | 0 | 0 | `stock_frontDisc` (26 / 102'264) | nein | 4 | Slot nicht in accessories.js (neu im Modell) |
| frontFender | 1 | 1 | `stock_frontFender` (8 / 92'812) | nein | 8 | Verlängerung am Serienkotflügel, Serienteil bleibt sichtbar |
| frontSignal | 1 | 1 | `stock_frontSignal` (24 / 35'704) | ja | 2 | ok |
| frontSlider | 3 | 3 | – | nein | 3 | ergänzt das Serienmodell, kein Serienteil auszublenden |
| frontWheel | 0 | 0 | – | nein | 1 | Slot nicht in accessories.js (neu im Modell) |
| frontWing | 2 | 2 | – | nein | 0 | keine Ankerpunkte |
| grip | 1 | 1 | `stock_grip` (3 / 52'916) | ja | 4 | ok |
| handGuard | 2 | 2 | – | nein | 2 | ergänzt das Serienmodell, kein Serienteil auszublenden |
| handlebar | 1 | 1 | `stock_handlebar` (13 / 43'428) | ja | 3 | ok |
| levers | 8 | 8 | `stock_levers` (37 / 97'268) | ja | 2 | ok |
| lowering | 2 | 2 | – | nein | 6 | ergänzt das Serienmodell, kein Serienteil auszublenden |
| mirror | 3 | 3 | `stock_mirror` (10 / 10'072) | ja | 2 | ok |
| passengerPegs | 1 | 1 | `stock_passengerPegs` (10 / 64'776) | ja | 4 | ok |
| plate | 5 | 5 | `stock_plate` (12 / 92'408) | ja | 9 | ok |
| radiatorGuard | 2 | 2 | – | nein | 3 | ergänzt das Serienmodell, kein Serienteil auszublenden |
| rearDisc | 1 | 1 | `stock_rearDisc` (22 / 88'008) | ja | 3 | ok |
| rearFender | 4 | 4 | `stock_rearFender` (9 / 54'750) | ja | 10 | ok |
| rearRack | 7 | 7 | – | nein | 2 | ergänzt das Serienmodell, kein Serienteil auszublenden |
| rearSignal | 2 | 2 | `stock_rearSignal` (24 / 23'342) | ja | 2 | ok |
| rearSlider | 1 | 1 | – | nein | 2 | ergänzt das Serienmodell, kein Serienteil auszublenden |
| reservoir | 1 | 1 | – | nein | 1 | ergänzt das Serienmodell, kein Serienteil auszublenden |
| riderPegs | 2 | 2 | `stock_riderPegs` (33 / 91'304) | ja | 7 | ok |
| riser | 2 | 2 | – | nein | 6 | ergänzt das Serienmodell, kein Serienteil auszublenden |
| screen | 6 | 6 | – | nein | 2 | ergänzt das Serienmodell, kein Serienteil auszublenden |
| seat | 6 | 6 | `stock_seat` (16 / 42'774) | ja | 2 | ok |
| seatCover | 2 | 2 | `stock_passengerSeat` (8 / 38'092) | ja | 3 | ok |
| sideBag | 3 | 3 | – | nein | 4 | ergänzt das Serienmodell, kein Serienteil auszublenden |
| sideRack | 5 | 5 | – | nein | 4 | ergänzt das Serienmodell, kein Serienteil auszublenden |
| sideWing | 2 | 2 | – | nein | 2 | ergänzt das Serienmodell, kein Serienteil auszublenden |
| stand | 2 | 2 | – | nein | 1 | ergänzt das Serienmodell, kein Serienteil auszublenden |
| standFoot | 2 | 2 | – | nein | 1 | ergänzt das Serienmodell, kein Serienteil auszublenden |
| tailLight | 1 | 1 | `stock_tailLight` (41 / 55'707) | ja | 3 | ok |
| tankBag | 1 | 1 | – | nein | 1 | ergänzt das Serienmodell, kein Serienteil auszublenden |
| tankRing | 3 | 3 | – | nein | 1 | ergänzt das Serienmodell, kein Serienteil auszublenden |

## Ankerpunkte je Slot

**bellyPan**: `belly_pan_left` M6 @ (41, 253, -152); `belly_pan_right` M6 @ (32, 251, 128)

**chain**: `chain_front_sprocket` 16T 525 @ (-94, 396, -113); `chain_rear_sprocket` @ (-715, 315, -113); `chain_rear_sprocket_face` 45T 525, 5x M10 on r 66 @ (-715, 315, -116); `chain_sprocket_studs` M10 x5 @ (-655, 334, -108); `front_sprocket` countershaft @ (-94, 396, -113)

**crashBar**: `frame_rear_upper_bolt_l` M12x1.25 @ (-167, 515, -172); `frame_rear_upper_bolt_r` M12x1.25 @ (-167, 515, 172)

**dayLight**: `daylight_left` @ (577, 804, -71); `daylight_right` @ (577, 804, 71)

**drainPlug**: `oil_drain_plug` M14x1.5 @ (105, 175, -58)

**engineCover**: `alternator_cover_centre` @ (47, 390, -242); `clutch_cover_centre` @ (-65, 454, 256)

**engineGuard**: `engine_guard_left` M6 @ (-6, 254, -144); `engine_guard_right` M6 @ (-73, 255, 123)

**exhaust**: `exhaust_hanger` M8 @ (-124, 254, 110); `exhaust_link_joint` OD 79 @ (144, 200, 14); `exhaust_outlet_L` OD 34 @ (-293, 154, -49); `exhaust_outlet_R` OD 34 @ (-289, 154, 47); `exhaust_port_1` 2x M8 stud @ (246, 518, 87); `exhaust_port_2` 2x M8 stud @ (246, 518, 0); `exhaust_port_3` 2x M8 stud @ (246, 518, -87)

**forkSeal**: `fork_seal_left` 41 mm stanchion @ (622, 497, -105); `fork_seal_right` 41 mm stanchion @ (622, 497, 105)

**frameSlider**: `engine_bracket_bolt_l0` M8 (estimated) @ (50, 625, -150); `engine_bracket_bolt_l1` M8 (estimated) @ (111, 647, -150); `engine_bracket_bolt_l2` M8 (estimated) @ (130, 606, -157); `engine_bracket_bolt_r0` M8 (estimated) @ (75, 638, 165); `engine_bracket_bolt_r1` M8 (estimated) @ (115, 638, 170); `engine_bracket_bolt_r2` M8 (estimated) @ (132, 660, 175); `frame_arm_bolt_l` M12x1.25 @ (268, 526, -186); `frame_arm_bolt_r` M12x1.25 @ (267, 513, 220); `pivot_l` @ (-188, 396, -172); `pivot_r` @ (-188, 396, 172)

**frontCaliper**: `front_caliper_L_ear_lower` M10 radial, 100 mm @ (598, 276, -95); `front_caliper_L_ear_upper` M10 radial, 100 mm @ (620, 373, -95); `front_caliper_R_ear_lower` M10 radial, 100 mm @ (598, 276, 95); `front_caliper_R_ear_upper` M10 radial, 100 mm @ (620, 373, 95); `front_caliper_lug_lower_left` M10, radial 100 mm @ (598, 276, -95); `front_caliper_lug_lower_right` M10, radial 100 mm @ (598, 276, 95); `front_caliper_lug_upper_left` M10, radial 100 mm @ (620, 373, -95); `front_caliper_lug_upper_right` M10, radial 100 mm @ (620, 373, 95)

**frontDisc**: `front_disc_L_boltcircle` M8 x5 on PCD 150 @ (715, 375, -60); `front_disc_L_centre` @ (715, 300, -62); `front_disc_R_boltcircle` M8 x5 on PCD 150 @ (715, 375, 60); `front_disc_R_centre` @ (715, 300, 62)

**frontFender**: `fork_fender_boss_lower_left` M6 @ (708, 423, -112); `fork_fender_boss_lower_right` M6 @ (708, 423, 112); `fork_fender_boss_upper_left` M6 @ (689, 474, -112); `fork_fender_boss_upper_right` M6 @ (689, 474, 112); `front_fender_bolt0_left` M6 @ (689, 474, -110); `front_fender_bolt0_right` M6 @ (689, 474, 110); `front_fender_bolt1_left` M6 @ (708, 423, -110); `front_fender_bolt1_right` M6 @ (708, 423, 110)

**frontSignal**: `front_signal_left` M10 @ (412, 719, -200); `front_signal_right` M10 @ (412, 719, 200)

**frontSlider**: `front_axle_head` axle 25 mm, hex socket 17 mm @ (715, 300, 124); `front_axle_left` axle 25 mm, hex socket right @ (715, 300, -121); `front_axle_right` axle 25 mm, hex socket right @ (715, 300, 121)

**frontWheel**: `front_axle` @ (715, 300, 0)

**grip**: `grip_end_left` @ (245, 1056, -373); `grip_end_right` @ (245, 1056, 374); `grip_start_left` @ (272, 1056, -277); `grip_start_right` @ (275, 1056, 266)

**handGuard**: `bar_end_thread_left` M6 @ (235, 1056, -409); `bar_end_thread_right` M6 @ (235, 1056, 409)

**handlebar**: `handlebar_clamp_centre` 26.6 mm (gemessen 26-27 mm) @ (369, 1007, 0); `handlebar_end_left` 22.2 mm @ (235, 1056, -409); `handlebar_end_right` 22.2 mm @ (235, 1056, 409)

**levers**: `lever_pivot_left` @ (340, 1036, -206); `lever_pivot_right` @ (385, 1025, 196)

**lowering**: `link_relay_pivot` M10 @ (-352, 450, 0); `link_tie_rod_frame` M10 @ (-262, 497, 0); `link_tie_rod_relay` M10 @ (-312, 482, 0); `shock_eye_front` M10 @ (-112, 611, 0); `shock_eye_rear` M10 @ (-357, 516, 0); `swingarm_pivot` pivot shaft @ (-188, 396, 0)

**mirror**: `mirror_thread_left` M10x1.25 @ (298, 1090, -172); `mirror_thread_right` M10x1.25 @ (303, 1091, 171)

**passengerPegs**: `passenger_bracket_bolt_l` M8x1.25 @ (-404, 642, -98); `passenger_bracket_bolt_r` M8x1.25 @ (-404, 642, 98); `passenger_peg_pivot_l` @ (-452, 534, -222); `passenger_peg_pivot_r` @ (-452, 534, 222)

**plate**: `plate_center` @ (-1052, 642, 0); `plate_holder_bolt0_left` M6 @ (-672, 797, -26); `plate_holder_bolt0_right` M6 @ (-672, 797, 26); `plate_holder_bolt1_left` M6 @ (-735, 793, -30); `plate_holder_bolt1_right` M6 @ (-735, 793, 30); `plate_slot_inner_left` M6 @ (-1024, 694, -45); `plate_slot_inner_right` M6 @ (-1024, 694, 45); `plate_slot_outer_left` M6 @ (-1024, 694, -61); `plate_slot_outer_right` M6 @ (-1024, 694, 61)

**radiatorGuard**: `radiator_front_centre` @ (395, 552, -8); `radiator_mount_L` M6 @ (351, 654, -200); `radiator_mount_R` M6 @ (351, 654, 183)

**rearDisc**: `rear_axle` @ (-715, 315, 0); `rear_disc_boltcircle` M8 x5 on PCD 144 @ (-660, 362, 79); `rear_disc_centre` @ (-715, 315, 82)

**rearFender**: `rear_fender_front_tab_left` @ (-430, 652, -55); `rear_fender_front_tab_right` @ (-430, 652, 55); `rear_fender_screw_e1_left` M6 @ (-646, 794, -36); `rear_fender_screw_e1_right` M6 @ (-646, 794, 36); `rear_fender_screw_e2_left` M6 @ (-549, 735, -88); `rear_fender_screw_e2_right` M6 @ (-549, 735, 88); `rear_fender_screw_e3_left` M6 @ (-494, 700, -121); `rear_fender_screw_e3_right` M6 @ (-494, 700, 121); `rear_fender_screw_e4_left` M6 @ (-470, 680, -96); `rear_fender_screw_e4_right` M6 @ (-470, 680, 96)

**rearRack**: `tail_cover_screw_left` M5 @ (-757, 848, -60); `tail_cover_screw_right` M5 @ (-757, 848, 60)

**rearSignal**: `rear_signal_left` M10 (est.) @ (-961, 773, -74); `rear_signal_right` M10 (est.) @ (-961, 773, 74)

**rearSlider**: `rear_axle_end_left` @ (-715, 315, -166); `rear_axle_end_right` @ (-715, 315, 150)

**reservoir**: `reservoir_cap_centre` @ (340, 1147, 133)

**riderPegs**: `rider_peg_bracket_bolt_lower_l` M8x1.25 @ (-215, 318, -175); `rider_peg_bracket_bolt_lower_r` M8x1.25 @ (-215, 318, 175); `rider_peg_bracket_bolt_upper_l` M8x1.25 @ (-234, 386, -175); `rider_peg_bracket_bolt_upper_r` M8x1.25 @ (-234, 386, 175); `rider_peg_pivot_l` @ (-300, 340, -186); `rider_peg_pivot_r` @ (-300, 340, 186); `shift_lever_pivot` @ (-75, 278, -190)

**riser**: `riser_bolt_left_front` M8 @ (383, 1037, -50); `riser_bolt_left_rear` M8 @ (337, 1015, -50); `riser_bolt_right_front` M8 @ (383, 1037, 50); `riser_bolt_right_rear` M8 @ (337, 1015, 50); `riser_left` M10 (estimated) @ (392, 956, -50); `riser_right` M10 (estimated) @ (392, 956, 50)

**screen**: `screen_mount_left` M5 @ (534, 950, -42); `screen_mount_right` M5 @ (534, 950, 42)

**seat**: `rider_seat_center` @ (-310, 833, 0); `rider_seat_front_hook` @ (-176, 717, 0)

**seatCover**: `pillion_seat_center` @ (-680, 939, 0); `pillion_seat_lock` @ (-517, 899, 0); `pillion_seat_rear_hook` @ (-790, 918, 0)

**sideBag**: `side_bag_strap_left` M6 @ (-549, 735, -88); `side_bag_strap_right` M6 @ (-549, 735, 88); `subframe_strut_bolt_l` M10x1.25 @ (-263, 524, -164); `subframe_strut_bolt_r` M10x1.25 @ (-263, 524, 164)

**sideRack**: `side_rack_left` M6 @ (-494, 700, -121); `side_rack_right` M6 @ (-494, 700, 121); `subframe_rail_bolt_l` M10x1.25 @ (-114, 663, -110); `subframe_rail_bolt_r` M10x1.25 @ (-114, 663, 110)

**sideWing**: `wing_left_front_screw` M5 @ (313, 783, -215); `wing_right_front_screw` M5 @ (313, 783, 215)

**stand**: `stand_pivot` M10x1.25 @ (-107, 233, -192)

**standFoot**: `stand_foot` @ (-335, 252, -196)

**tailLight**: `tail_light_center` @ (-807, 877, 0); `tail_light_mount_left` M5 @ (-757, 872, -40); `tail_light_mount_right` M5 @ (-757, 872, 40)

**tankBag**: `tank_top_centre` @ (-40, 983, 0)

**tankRing**: `tank_filler_centre` 5x M5 on radius 46.4 at 0, +-65, +-130 deg, ring diameter 109 @ (82, 998, 0)

