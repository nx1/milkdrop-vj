//! Novation Launch Control XL MK2 SysEx LED Feedback (`Stage 4B-3`).
//!
//! Verified against the *Novation Launch Control XL Programmer's Reference Guide* and our
//! `4B-1` hardware probe (`logs/midi_probe.log` confirmed header `F0 00 20 29 02 11` and
//! template byte `0x00` = User Template #1, `0x08` = Factory Template #1).
//!
//! SysEx LED command format:
//! `F0 00 20 29 02 11 78 <template> [<led_index> <color_byte>]... F7`
//!
//! Color byte formula (normal static flag `0x0C`):
//! `color = (green << 4) | red | 0x0C` where `red, green in 0..=3`.
//! - Bi-color LEDs (Knobs `0x00..=0x17`, Track Focus `0x18..=0x1F`, Track Control `0x20..=0x27`)
//!   display Off, Red, Green, Amber, and Yellow.
//! - Single-color LEDs (Side `0x28..=0x2B` and Arrows `0x2C..=0x2F`) respond to the Red bits
//!   (`0x0C` off, `0x0D` low, `0x0F` full).

/// Total addressable LED slots on Launch Control XL MK2 (`0x00..=0x2F`).
pub const LCXL_LED_COUNT: usize = 48;

/// Default target template slot (`0x00` = User Template #1, `Ch 1`).
pub const LCXL_USER_TEMPLATE_1: u8 = 0x00;

/// Verified MK1/MK2 SysEx prefix (`F0 00 20 29 02 11`) + Set LED command (`78`).
const LCXL_SYSEX_LED_HEADER: [u8; 7] = [0xF0, 0x00, 0x20, 0x29, 0x02, 0x11, 0x78];

/// Verified MK1/MK2 Template-Change notification prefix (`F0 00 20 29 02 11 77`).
const LCXL_SYSEX_TEMPLATE_PREFIX: [u8; 7] = [0xF0, 0x00, 0x20, 0x29, 0x02, 0x11, 0x77];

/// Official Launch Control XL MK2 LED color velocity bytes (normal static flag `0x0C`).
pub mod led_color {
    pub const OFF: u8 = 0x0C;
    pub const RED_LOW: u8 = 0x0D;
    pub const RED_FULL: u8 = 0x0F;
    pub const GREEN_LOW: u8 = 0x1C;
    pub const GREEN_FULL: u8 = 0x3C;
    pub const AMBER_LOW: u8 = 0x1D;
    pub const AMBER_FULL: u8 = 0x3F;
    pub const YELLOW_FULL: u8 = 0x3E;

    /// Computes a static Launch Control XL LED byte from `red` (`0..=3`) and `green` (`0..=3`).
    pub const fn encode(red: u8, green: u8) -> u8 {
        let r = if red > 3 { 3 } else { red };
        let g = if green > 3 { 3 } else { green };
        (g << 4) | r | 0x0C
    }
}

/// Official Launch Control XL MK2 hardware LED indices (`0x00..=0x2F`).
pub mod led_idx {
    // Knob Row 1 (Send A, cols 1-8): 0x00..=0x07
    pub const KNOB_R1_COL1: usize = 0x00; // FX1 Hue
    pub const KNOB_R1_COL2: usize = 0x01; // FX1 Colorize
    pub const KNOB_R1_COL3: usize = 0x02; // FX1 Vibrance / Black Crush
    pub const KNOB_R1_COL4: usize = 0x03; // Input Trim Gain
    pub const KNOB_R1_COL5: usize = 0x04; // Beat Pulse Strength

    // Knob Row 2 (Send B, cols 1-8): 0x08..=0x0F
    pub const KNOB_R2_COL1: usize = 0x08; // FX2 Feedback Trails
    pub const KNOB_R2_COL2: usize = 0x09; // FX2 RGB Prism
    pub const KNOB_R2_COL3: usize = 0x0A; // FX2 Blacklight Edge

    // Track Focus Pads (Row 1, cols 1-8): 0x18..=0x1F (Deck A Hot Banks 1-4, Deck B Hot Banks 1-4)
    pub const TRACK_FOCUS_BASE: usize = 0x18;

    // Track Control Pads (Row 2, cols 1-8): 0x20..=0x27 (Kills + FX2 Hit / FX1 BLK Toggle)
    pub const DECK_A_BASS_KILL: usize = 0x20;
    pub const DECK_A_MID_KILL: usize = 0x21;
    pub const DECK_A_TREBLE_KILL: usize = 0x22;
    pub const FX2_HIT: usize = 0x23;
    pub const FX1_INVERT_DARK: usize = 0x24;
    pub const DECK_B_TREBLE_KILL: usize = 0x25;
    pub const DECK_B_MID_KILL: usize = 0x26;
    pub const DECK_B_BASS_KILL: usize = 0x27;

    // Side Buttons (single-color LEDs): 0x28..=0x2B
    pub const SIDE_DEVICE: usize = 0x28;
    pub const SIDE_MUTE: usize = 0x29;
    pub const SIDE_SOLO: usize = 0x2A;
    pub const SIDE_RECORD_ARM: usize = 0x2B;

    // Arrow Buttons (single-color LEDs): 0x2C..=0x2F
    pub const ARROW_UP: usize = 0x2C;
    pub const ARROW_DOWN: usize = 0x2D;
    pub const ARROW_LEFT: usize = 0x2E;
    pub const ARROW_RIGHT: usize = 0x2F;
}

/// Snapshot of live console state used to compute all 48 Launch Control XL MK2 LEDs.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default)]
pub struct LcxlLedSnapshot {
    // Hot-Preset Banks (4 slots per deck)
    pub deck_a_bank_assigned: [bool; 4],
    pub deck_a_bank_loaded: [bool; 4],
    pub deck_b_bank_assigned: [bool; 4],
    pub deck_b_bank_loaded: [bool; 4],
    // Per-deck EQ Kill toggles
    pub deck_a_eq_kills: [bool; 3], // [bass, mid, treble]
    pub deck_b_eq_kills: [bool; 3], // [bass, mid, treble]
    // Stage 6B FX states
    pub fx1_hue_active: bool,
    pub fx1_colorize_active: bool,
    pub fx1_vibrance_active: bool,
    pub fx1_invert_active: bool,
    pub fx1_invert_dark_safe: bool,
    pub fx2_trails_active: bool,
    pub fx2_rgb_prism_active: bool,
    pub fx2_edge_active: bool,
    pub fx2_hit_active: bool,
    // Audio Trim & Clipping
    pub audio_trim_modified: bool,
    pub audio_clip_or_over: bool,
    // Master / Beat / Modifier / Blend
    pub blackout_on: bool,
    pub force_modifier_held: bool,
    pub has_bpm: bool,
    pub beat_flash_active: bool,
    pub non_default_blend_mode: bool,
    pub library_has_presets: bool,
}

/// Computes the 48-byte LED color table (`0x00..=0x2F`) for Launch Control XL MK2 from live state.
pub fn compute_lcxl_led_frame(snap: &LcxlLedSnapshot) -> [u8; LCXL_LED_COUNT] {
    let mut leds = [led_color::OFF; LCXL_LED_COUNT];

    // Knob Row 1 indicators (FX1: Hue, Colorize, Vibrance + Input Trim + Beat Strength)
    leds[led_idx::KNOB_R1_COL1] = if snap.fx1_hue_active {
        led_color::GREEN_FULL
    } else {
        led_color::OFF
    };
    leds[led_idx::KNOB_R1_COL2] = if snap.fx1_colorize_active {
        led_color::GREEN_FULL
    } else {
        led_color::OFF
    };
    leds[led_idx::KNOB_R1_COL3] = if snap.fx1_vibrance_active {
        led_color::GREEN_FULL
    } else {
        led_color::OFF
    };
    leds[led_idx::KNOB_R1_COL4] = if snap.audio_clip_or_over {
        led_color::RED_FULL
    } else if snap.audio_trim_modified {
        led_color::AMBER_FULL
    } else {
        led_color::GREEN_LOW
    };
    leds[led_idx::KNOB_R1_COL5] = if snap.beat_flash_active {
        led_color::GREEN_FULL
    } else {
        led_color::GREEN_LOW
    };

    // Knob Row 2 indicators (FX2: Trails, RGB Prism, Blacklight Edge)
    leds[led_idx::KNOB_R2_COL1] = if snap.fx2_trails_active {
        led_color::AMBER_FULL
    } else {
        led_color::OFF
    };
    leds[led_idx::KNOB_R2_COL2] = if snap.fx2_rgb_prism_active {
        led_color::AMBER_FULL
    } else {
        led_color::OFF
    };
    leds[led_idx::KNOB_R2_COL3] = if snap.fx2_edge_active {
        led_color::AMBER_FULL
    } else {
        led_color::OFF
    };

    // Track Focus Pads (Row 1): Deck A Hot Banks (Green) & Deck B Hot Banks (Amber)
    for slot in 0..4 {
        leds[led_idx::TRACK_FOCUS_BASE + slot] = if snap.deck_a_bank_loaded[slot] {
            led_color::GREEN_FULL
        } else if snap.deck_a_bank_assigned[slot] {
            led_color::GREEN_LOW
        } else {
            led_color::OFF
        };
        leds[led_idx::TRACK_FOCUS_BASE + 4 + slot] = if snap.deck_b_bank_loaded[slot] {
            led_color::AMBER_FULL
        } else if snap.deck_b_bank_assigned[slot] {
            led_color::AMBER_LOW
        } else {
            led_color::OFF
        };
    }

    // Track Control Pads (Row 2): EQ Kills (Deck B mirrored!) + FX2 Hit & FX1 BLK Toggle
    leds[led_idx::DECK_A_BASS_KILL] = if snap.deck_a_eq_kills[0] {
        led_color::RED_FULL
    } else {
        led_color::GREEN_LOW
    };
    leds[led_idx::DECK_A_MID_KILL] = if snap.deck_a_eq_kills[1] {
        led_color::RED_FULL
    } else {
        led_color::GREEN_LOW
    };
    leds[led_idx::DECK_A_TREBLE_KILL] = if snap.deck_a_eq_kills[2] {
        led_color::RED_FULL
    } else {
        led_color::GREEN_LOW
    };
    leds[led_idx::FX2_HIT] = if snap.fx2_hit_active {
        led_color::AMBER_FULL
    } else {
        led_color::OFF
    };
    leds[led_idx::FX1_INVERT_DARK] = if snap.fx1_invert_dark_safe {
        led_color::GREEN_LOW
    } else {
        led_color::OFF
    };
    // Deck B EQ Kills are mirrored left-to-right: Col 6 = Treble, Col 7 = Mid, Col 8 = Bass.
    leds[led_idx::DECK_B_TREBLE_KILL] = if snap.deck_b_eq_kills[2] {
        led_color::RED_FULL
    } else {
        led_color::AMBER_LOW
    };
    leds[led_idx::DECK_B_MID_KILL] = if snap.deck_b_eq_kills[1] {
        led_color::RED_FULL
    } else {
        led_color::AMBER_LOW
    };
    leds[led_idx::DECK_B_BASS_KILL] = if snap.deck_b_eq_kills[0] {
        led_color::RED_FULL
    } else {
        led_color::AMBER_LOW
    };

    // Side buttons (single-color LEDs: use OFF / RED_LOW / RED_FULL)
    leds[led_idx::SIDE_DEVICE] = if snap.force_modifier_held {
        led_color::RED_FULL
    } else {
        led_color::RED_LOW
    };
    leds[led_idx::SIDE_MUTE] = if snap.blackout_on {
        led_color::RED_FULL
    } else {
        led_color::OFF
    };
    leds[led_idx::SIDE_SOLO] = if snap.has_bpm && snap.beat_flash_active {
        led_color::RED_FULL
    } else if snap.has_bpm {
        led_color::RED_LOW
    } else {
        led_color::OFF
    };
    leds[led_idx::SIDE_RECORD_ARM] = if snap.beat_flash_active {
        led_color::RED_FULL
    } else {
        led_color::RED_LOW
    };

    // Arrow buttons (single-color LEDs)
    let nav_color = if snap.library_has_presets {
        led_color::RED_LOW
    } else {
        led_color::OFF
    };
    leds[led_idx::ARROW_UP] = nav_color;
    leds[led_idx::ARROW_DOWN] = nav_color;
    leds[led_idx::ARROW_LEFT] = if snap.non_default_blend_mode {
        led_color::RED_FULL
    } else {
        led_color::RED_LOW
    };
    leds[led_idx::ARROW_RIGHT] = if snap.fx1_invert_active {
        led_color::RED_FULL
    } else {
        led_color::OFF
    };

    leds
}

/// Builds a single batched SysEx message containing ONLY the LED indices whose color changed
/// compared to `previous` (or all 48 LEDs when `previous` is `None`).
/// Returns `None` if nothing changed.
pub fn build_lcxl_sysex_diff(
    template: u8,
    previous: Option<&[u8; LCXL_LED_COUNT]>,
    next: &[u8; LCXL_LED_COUNT],
) -> Option<Vec<u8>> {
    let mut msg = Vec::with_capacity(9 + LCXL_LED_COUNT * 2);
    msg.extend_from_slice(&LCXL_SYSEX_LED_HEADER);
    msg.push(template & 0x0F);

    let mut pairs = 0usize;
    for (idx, &val) in next.iter().enumerate() {
        let changed = previous.map(|prev| prev[idx] != val).unwrap_or(true);
        if changed {
            msg.push(idx as u8);
            msg.push(val & 0x7F);
            pairs += 1;
        }
    }

    if pairs == 0 {
        return None;
    }
    msg.push(0xF7);
    Some(msg)
}

/// Builds a single SysEx frame turning all 48 LEDs on `template` cleanly OFF (`0x0C`).
pub fn build_lcxl_all_off_sysex(template: u8) -> Vec<u8> {
    let off = [led_color::OFF; LCXL_LED_COUNT];
    build_lcxl_sysex_diff(template, None, &off).expect("all-off frame has 48 pairs")
}

/// Decodes a Launch Control XL MK1/MK2 template-change SysEx notification
/// (`F0 00 20 29 02 11 77 <template> F7`), returning the template slot (`0..=15`).
pub fn decode_lcxl_template_change_sysex(msg: &[u8]) -> Option<u8> {
    if msg.len() == 9 && msg[..7] == LCXL_SYSEX_TEMPLATE_PREFIX && msg[8] == 0xF7 {
        Some(msg[7] & 0x0F)
    } else {
        None
    }
}

/// Formats a Launch Control XL template slot (`0..=7` User 1–8, `8..=15` Factory 1–8).
pub fn format_lcxl_template_name(slot: u8) -> String {
    if slot < 8 {
        format!("User Template #{}", slot + 1)
    } else {
        format!("Factory Template #{}", (slot - 8) + 1)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn led_color_encoding_matches_novation_programmers_reference() {
        assert_eq!(led_color::encode(0, 0), 0x0C); // Off
        assert_eq!(led_color::encode(1, 0), 0x0D); // Red Low
        assert_eq!(led_color::encode(3, 0), 0x0F); // Red Full
        assert_eq!(led_color::encode(0, 1), 0x1C); // Green Low
        assert_eq!(led_color::encode(0, 3), 0x3C); // Green Full
        assert_eq!(led_color::encode(1, 1), 0x1D); // Amber Low
        assert_eq!(led_color::encode(3, 3), 0x3F); // Amber Full
        assert_eq!(led_color::encode(2, 3), 0x3E); // Yellow Full
    }

    #[test]
    fn sysex_diff_batches_only_changed_indices_and_all_off_clears_all_48() {
        let mut snap = LcxlLedSnapshot::default();
        snap.deck_a_bank_assigned = [true, true, false, false];
        snap.deck_a_bank_loaded = [true, false, false, false];
        snap.deck_b_eq_kills = [true, false, false]; // Bass kill -> Col 8 (0x27)
        snap.blackout_on = true;

        let frame1 = compute_lcxl_led_frame(&snap);
        assert_eq!(frame1[led_idx::TRACK_FOCUS_BASE], led_color::GREEN_FULL);
        assert_eq!(frame1[led_idx::TRACK_FOCUS_BASE + 1], led_color::GREEN_LOW);
        assert_eq!(frame1[led_idx::TRACK_FOCUS_BASE + 2], led_color::OFF);
        assert_eq!(frame1[led_idx::DECK_B_BASS_KILL], led_color::RED_FULL);
        assert_eq!(frame1[led_idx::SIDE_MUTE], led_color::RED_FULL);

        // Full frame when previous is None: 8 header/template + 48*2 + 1 F7 = 105 bytes.
        let full = build_lcxl_sysex_diff(LCXL_USER_TEMPLATE_1, None, &frame1).unwrap();
        assert_eq!(full.len(), 8 + 48 * 2 + 1);
        assert_eq!(&full[..8], &[0xF0, 0x00, 0x20, 0x29, 0x02, 0x11, 0x78, 0x00]);
        assert_eq!(*full.last().unwrap(), 0xF7);

        // Identical frame produces None (zero redundant USB MIDI writes).
        assert!(build_lcxl_sysex_diff(LCXL_USER_TEMPLATE_1, Some(&frame1), &frame1).is_none());

        // Toggling blackout OFF changes ONLY 1 LED (SIDE_MUTE = 0x29 -> 0x0C): 8 + 2 + 1 = 11 bytes!
        snap.blackout_on = false;
        let frame2 = compute_lcxl_led_frame(&snap);
        let diff = build_lcxl_sysex_diff(LCXL_USER_TEMPLATE_1, Some(&frame1), &frame2).unwrap();
        assert_eq!(
            diff,
            vec![0xF0, 0x00, 0x20, 0x29, 0x02, 0x11, 0x78, 0x00, 0x29, 0x0C, 0xF7]
        );

        // All-off clears all 48 indices cleanly to 0x0C.
        let off = build_lcxl_all_off_sysex(LCXL_USER_TEMPLATE_1);
        assert_eq!(off.len(), 105);
        for i in 0..48 {
            assert_eq!(off[8 + i * 2], i as u8);
            assert_eq!(off[8 + i * 2 + 1], led_color::OFF);
        }
    }

    #[test]
    fn decodes_verified_template_change_sysex_from_probe() {
        // Exact frame captured in logs/midi_probe.log when pressing Factory Template 1!
        let factory1 = [0xF0, 0x00, 0x20, 0x29, 0x02, 0x11, 0x77, 0x08, 0xF7];
        assert_eq!(decode_lcxl_template_change_sysex(&factory1), Some(0x08));
        assert_eq!(format_lcxl_template_name(0x08), "Factory Template #1");
        assert_eq!(format_lcxl_template_name(0x00), "User Template #1");
        assert_eq!(decode_lcxl_template_change_sysex(&[0xB0, 80, 127]), None);
    }
}
