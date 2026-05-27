#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════╗
║          IRON DOME DEFENSE SIMULATION                            ║
║   Educational simulation of Iron Dome's algorithmic logic        ║
║   Run: python iron_dome_simulation.py                            ║
║   Open: http://localhost:5000                                    ║
╚══════════════════════════════════════════════════════════════════╝
"""

from flask import Flask, render_template_string, jsonify, request
import math, random, json

app = Flask(__name__)

# ──────────────────────────────────────────────────────────────────
# WEAPON SPECIFICATIONS  (real-world approximate parameters)
# ──────────────────────────────────────────────────────────────────
WEAPONS = {
    "qassam": {
        "id": "qassam", "name": "Qassam Rocket", "icon": "🚀",
        "range_km": 10, "velocity_ms": 200, "warhead_kg": 5,
        "detection_time_s": 3.0, "arc_height": 0.22,
        "color": "#ff4455", "threat_color": "#ff6677",
        "origin": "Hamas-manufactured",
        "desc": "Homemade steel-tube rocket, fertilizer warhead. Unguided, short range.",
        "fun_fact": "Made from water pipes, sugar & potassium nitrate."
    },
    "grad": {
        "id": "grad", "name": "Grad BM-21 Rocket", "icon": "🎯",
        "range_km": 20, "velocity_ms": 690, "warhead_kg": 18,
        "detection_time_s": 2.0, "arc_height": 0.28,
        "color": "#ff8800", "threat_color": "#ffaa44",
        "origin": "Soviet-era (smuggled)",
        "desc": "Multiple Launch Rocket System (MLRS). Higher velocity makes interception harder.",
        "fun_fact": "Can fire 40 rockets in 20 seconds."
    },
    "mortar": {
        "id": "mortar", "name": "120mm Mortar Shell", "icon": "💣",
        "range_km": 5, "velocity_ms": 100, "warhead_kg": 3,
        "detection_time_s": 4.0, "arc_height": 0.40,
        "color": "#ddaa00", "threat_color": "#ffcc44",
        "origin": "Various sources",
        "desc": "High-arc fire. Very short flight time means minimal intercept window.",
        "fun_fact": "Flight time can be under 15 seconds — a true reaction-time test."
    },
    "artillery": {
        "id": "artillery", "name": "155mm Artillery Shell", "icon": "💥",
        "range_km": 30, "velocity_ms": 900, "warhead_kg": 45,
        "detection_time_s": 1.5, "arc_height": 0.18,
        "color": "#ff3300", "threat_color": "#ff6644",
        "origin": "State-level threat",
        "desc": "High-velocity, heavy warhead. Maximum interception difficulty.",
        "fun_fact": "Near the edge of Iron Dome's performance envelope."
    },
    "fajr5": {
        "id": "fajr5", "name": "Fajr-5 Rocket", "icon": "🔴",
        "range_km": 75, "velocity_ms": 700, "warhead_kg": 90,
        "detection_time_s": 2.0, "arc_height": 0.35,
        "color": "#cc0033", "threat_color": "#ee2255",
        "origin": "Iran (smuggled via tunnels)",
        "desc": "Long-range Iranian rocket. Can reach Tel Aviv from Gaza.",
        "fun_fact": "Weighs 900 kg. Iron Dome was upgraded specifically for this."
    }
}

# ──────────────────────────────────────────────────────────────────
# IRON DOME ALGORITHM ENGINE  (Python backend logic)
# ──────────────────────────────────────────────────────────────────
class IronDomeAlgorithm:
    RADAR_RANGE_KM    = 70    # EL/M-2084 detection range
    TAMIR_VELOCITY_MS = 900   # Tamir interceptor cruise speed
    TAMIR_MAX_G       = 50    # Lateral maneuverability
    NAV_CONST         = 4     # Proportional Navigation constant N'

    # ── Step 1: Radar Detection ──────────────────────────────────
    def step1_radar(self, w):
        rcs  = round(random.uniform(0.005, 0.15), 4)
        snr  = round(18 + 10*math.log10(max(rcs,0.001)/0.01) + random.uniform(-3,3), 1)
        fD   = round(2 * w["velocity_ms"] * 1.35e9 / 3e8)
        return {
            "num": 1, "step": "RADAR DETECTION",
            "component": "EL/M-2084 AESA Multi-Mission Radar",
            "status": "pending",
            "fields": [
                ("Radar Type",       "Active Electronically Scanned Array (AESA)"),
                ("Frequency Band",   "L-band  1–2 GHz"),
                ("Rotation Speed",   "30 RPM  (360° every 2 sec)"),
                ("Detected Velocity",f"{w['velocity_ms']} m/s"),
                ("Radar Cross Section", f"{rcs} m²"),
                ("Signal-to-Noise",  f"{snr} dB"),
                ("Doppler Shift f_d",f"{fD} Hz"),
                ("Detection at",     f"T + {w['detection_time_s']} s after launch"),
            ],
            "formula": "f_d = 2 · v · f₀ / c",
            "alert":   f"⚠ OBJECT DETECTED | Velocity {w['velocity_ms']} m/s | Doppler {fD} Hz",
            "plain":   f"The radar's spinning beam bounced off the rocket and measured a Doppler shift of {fD} Hz — confirming a fast-moving projectile, not a bird or aircraft."
        }

    # ── Step 2: Track Initiation (Kalman Filter) ─────────────────
    def step2_track(self, w, det):
        tid  = f"TRK-{random.randint(1000,9999)}"
        conf = round(random.uniform(0.91, 0.99)*100, 1)
        return {
            "num": 2, "step": "TRACK INITIATION",
            "component": "Track Correlation Processor + Kalman Filter",
            "status": "pending",
            "fields": [
                ("Track ID",         tid),
                ("Confidence",       f"{conf}%"),
                ("Filter Type",      "6-state Extended Kalman Filter"),
                ("State Vector",     f"[x, y, vx≈{int(w['velocity_ms']*0.71)}, vy≈{int(w['velocity_ms']*0.71)}]"),
                ("Process Noise Q",  "0.10"),
                ("Measurement Noise R", "±5.0 m"),
                ("Update Rate",      "30 Hz"),
            ],
            "formula": "K = P·Hᵀ·(H·P·Hᵀ + R)⁻¹",
            "alert":   f"✅ TRACK CREATED: {tid}  |  Confidence {conf}%",
            "plain":   f"Multiple radar pings are fused into one smooth track (ID {tid}). The Kalman filter removes noise — like autocorrect for missile positions.",
            "track_id": tid
        }

    # ── Step 3: Trajectory Prediction ────────────────────────────
    def step3_trajectory(self, w):
        g      = 9.81
        v0     = w["velocity_ms"]
        ang    = 45
        tof    = round(2 * v0 * math.sin(math.radians(ang)) / g, 1)
        maxalt = int((v0 * math.sin(math.radians(ang)))**2 / (2*g))
        rng    = round(w["range_km"], 1)
        pip    = {"lat": round(31.77 + random.uniform(-0.05,0.05),4),
                  "lon": round(34.65 + random.uniform(-0.05,0.05),4)}
        return {
            "num": 3, "step": "TRAJECTORY PREDICTION",
            "component": "Ballistic Trajectory Processor (BTP)",
            "status": "pending",
            "fields": [
                ("Launch Angle",     f"{ang}°"),
                ("Initial Velocity", f"{v0} m/s"),
                ("Time of Flight",   f"{tof} s"),
                ("Max Altitude",     f"{maxalt} m  ({round(maxalt/1000,1)} km)"),
                ("Predicted Range",  f"{rng} km"),
                ("PIP Coordinates",  f"{pip['lat']}°N,  {pip['lon']}°E"),
                ("Drag Coefficient", "0.30 (applied)"),
                ("Wind Correction",  f"{round(random.uniform(-10,10),1)} m/s"),
            ],
            "formula": "y(t) = v₀·sin θ·t − ½g·t²",
            "alert":   f"🎯 PIP CALCULATED | {pip['lat']}°N  {pip['lon']}°E | ToF {tof} s",
            "plain":   f"Using Newton's equations of motion, the computer predicts the rocket will land at {pip['lat']}°N, {pip['lon']}°E in {tof} seconds — right over a populated area.",
            "pip": pip, "tof": tof
        }

    # ── Step 4: Threat Assessment (BMC²) ─────────────────────────
    def step4_assess(self, w, traj):
        ws = min(w["warhead_kg"] / 50.0, 1.0) * 4.0
        vs = min(w["velocity_ms"] / 900.0, 1.0) * 3.0
        rs = min(w["range_km"]   / 75.0,  1.0) * 3.0
        total = ws + vs + rs
        level = ("CRITICAL" if total > 7 else
                 "HIGH"     if total > 5 else
                 "MEDIUM"   if total > 3 else "LOW")
        shots = 2 if total > 6 else 1
        return {
            "num": 4, "step": "THREAT ASSESSMENT",
            "component": "BMC² — Battle Management & Control",
            "status": "pending",
            "fields": [
                ("Threat Level",     level),
                ("Score",            f"{total:.1f} / 10"),
                ("Warhead Sub-score",f"{ws:.1f}/4  ({w['warhead_kg']} kg)"),
                ("Velocity Sub-score",f"{vs:.1f}/3  ({w['velocity_ms']} m/s)"),
                ("Range Sub-score",  f"{rs:.1f}/3  ({w['range_km']} km)"),
                ("PIP in Pop. Area", "YES ⚠"),
                ("Decision",         "ENGAGE"),
                ("Interceptors Alloc.",f"{shots}  Tamir missile(s)"),
                ("Interceptor Cost", "~$50,000 USD each"),
            ],
            "formula": "Score = f(warhead, velocity, range, population_density)",
            "alert":   f"🚨 {level} THREAT | Score {total:.1f}/10 | ENGAGE with {shots} interceptor(s)",
            "plain":   f"The BMC² computer scored this threat {total:.1f}/10. Key insight: Iron Dome does NOT fire at rockets heading to empty fields — saving interceptors for real dangers.",
            "level": level, "shots": shots
        }

    # ── Step 5: Intercept Solution (Proportional Navigation) ─────
    def step5_intercept(self, w, assess):
        tv     = self.TAMIR_VELOCITY_MS
        cv     = tv + w["velocity_ms"]
        irng   = round(w["range_km"] * 0.65, 1)
        ilt    = round(irng * 1000 / cv, 1)
        launch = round(w["detection_time_s"] + 2.5, 1)
        ialt   = max(500, int(w["velocity_ms"] * 12 - 9.81 * 6**2))
        ialt   = min(ialt, 12000)
        return {
            "num": 5, "step": "INTERCEPT SOLUTION",
            "component": "Fire Control Radar + Proportional Navigation",
            "status": "pending",
            "fields": [
                ("Guidance Law",     f"Proportional Navigation  N'={self.NAV_CONST}"),
                ("Tamir Speed",      f"{tv} m/s"),
                ("Closing Velocity", f"{cv} m/s"),
                ("Intercept Range",  f"{irng} km"),
                ("Intercept Altitude",f"{ialt} m"),
                ("Time to Intercept",f"{ilt} s"),
                ("Tamir Launch",     f"T + {launch} s after detection"),
                ("Max Maneuver",     f"{self.TAMIR_MAX_G} g"),
            ],
            "formula": "a_cmd = N' · V_close · λ̇  (λ = Line-of-Sight angle)",
            "alert":   f"🚀 LAUNCH AUTH | T+{launch}s | Intercept at {ialt}m | N'={self.NAV_CONST}",
            "plain":   f"Proportional Navigation means: Tamir steers proportionally to how fast the Line-of-Sight angle is changing. If the angle stops changing, Tamir is on a collision course.",
            "launch_delay": launch, "ialt": ialt
        }

    # ── Step 6: Engagement Result ─────────────────────────────────
    def step6_result(self, assess):
        pk_map = {"LOW": 0.95, "MEDIUM": 0.92, "HIGH": 0.88, "CRITICAL": 0.85}
        pk     = pk_map.get(assess["level"], 0.90)
        success = random.random() < pk
        miss_d  = round(random.uniform(0.5, 3.0) if success else random.uniform(9, 28), 1)
        return {
            "num": 6, "step": "ENGAGEMENT RESULT",
            "component": "Tamir Interceptor — Proximity Fuse",
            "status": "pending",
            "success": success,
            "fields": [
                ("Terminal Seeker",  "Active Radar Homing"),
                ("Fuse Type",        "Proximity + Impact"),
                ("Warhead",          "High-Velocity Fragmentation (HVF)"),
                ("Lethal Radius",    "≈ 5–10 metres"),
                ("Miss Distance",    f"{miss_d} m"),
                ("Kill Probability", f"{pk*100:.0f}%"),
                ("Result",           "✅ INTERCEPT SUCCESSFUL" if success else "❌ MISS"),
            ],
            "formula": "P_kill ≈ 1 − exp(−(r_lethal / miss_dist)²)",
            "alert":   ("✅ INTERCEPTED! Proximity fuse fragmented the warhead in flight!"
                        if success else
                        "❌ MISS — Secondary defenses (shelters / Patriot) activated."),
            "plain":   ("The Tamir detonated its fragmentation warhead within lethal range. Hundreds of metal fragments shredded the incoming rocket mid-air — population safe."
                        if success else
                        f"The Tamir missed by {miss_d} m — just outside the lethal radius. Sirens continue; people head to shelters.")
        }

    def run(self, weapon_id, team):
        w  = WEAPONS.get(weapon_id, WEAPONS["qassam"])
        s1 = self.step1_radar(w)
        s2 = self.step2_track(w, s1)
        s3 = self.step3_trajectory(w)
        s4 = self.step4_assess(w, s3)
        s5 = self.step5_intercept(w, s4)
        s6 = self.step6_result(s4)
        return {
            "weapon":    w,
            "team":      team,
            "steps":     [s1, s2, s3, s4, s5, s6],
            "success":   s6["success"],
            "track_id":  s2["track_id"],
            "threat_level": s4["level"],
            "interceptors": s4["shots"]
        }

algo = IronDomeAlgorithm()

# ──────────────────────────────────────────────────────────────────
# FLASK ROUTES
# ──────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/api/simulate", methods=["POST"])
def simulate():
    d = request.json or {}
    return jsonify(algo.run(d.get("weapon","qassam"), d.get("team","attacker")))

@app.route("/api/weapons")
def weapons():
    return jsonify(list(WEAPONS.values()))

# ──────────────────────────────────────────────────────────────────
# HTML  TEMPLATE
# ──────────────────────────────────────────────────────────────────
HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Iron Dome Simulation</title>
<link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Share+Tech+Mono&family=Rajdhani:wght@300;500;700&display=swap" rel="stylesheet">
<style>
:root {
  --bg0:#020c18; --bg1:#06152a; --bg2:#0b2040;
  --green:#00ff88; --green2:#00cc66; --green3:#004422;
  --radar:#00ff41; --blue:#4fc3f7; --blue2:#29b6f6;
  --red:#ff2244; --orange:#ff8800; --yellow:#ffcc00;
  --white:#e8f4f8; --gray:#3a5060; --dim:#1a3040;
  --border:rgba(0,255,136,0.25);
}
*{margin:0;padding:0;box-sizing:border-box}
body{background:var(--bg0);color:var(--white);font-family:'Rajdhani',sans-serif;
     overflow:hidden;height:100vh;width:100vw;user-select:none}

/* ── SCREENS ── */
.screen{position:fixed;inset:0;display:flex;flex-direction:column;
        align-items:center;justify-content:center;
        transition:opacity .4s,transform .4s;z-index:10}
.screen.hidden{opacity:0;pointer-events:none;transform:scale(0.97)}

/* ── WELCOME ── */
#s-welcome{background:radial-gradient(ellipse 120% 100% at 50% 110%,
            #001435 0%,var(--bg0) 65%)}
#starfield{position:absolute;inset:0;z-index:0}
.w-content{position:relative;z-index:1;text-align:center}
.w-dome{font-size:5rem;margin-bottom:.5rem;
        animation:pulse 2.4s ease-in-out infinite;
        filter:drop-shadow(0 0 30px #4fc3f7)}
@keyframes pulse{0%,100%{transform:scale(1) rotate(-2deg)}
                 50%{transform:scale(1.08) rotate(2deg)}}
.w-title{font-family:'Orbitron',monospace;font-size:clamp(1.4rem,3vw,2.6rem);
         font-weight:900;letter-spacing:.06em;line-height:1.2;
         background:linear-gradient(135deg,#4fc3f7,#00ff88,#4fc3f7);
         -webkit-background-clip:text;-webkit-text-fill-color:transparent;
         background-clip:text;margin-bottom:.5rem}
.w-sub{font-size:1.1rem;color:#7ab8d4;letter-spacing:.2em;margin-bottom:2rem;
       font-family:'Share Tech Mono',monospace}
.w-chips{display:flex;gap:1.2rem;justify-content:center;flex-wrap:wrap;margin-bottom:2.5rem}
.chip{background:rgba(0,255,136,.07);border:1px solid var(--border);
      padding:.35rem 1rem;border-radius:2px;font-family:'Share Tech Mono',monospace;
      font-size:.75rem;color:var(--green);letter-spacing:.1em}
.btn-start{font-family:'Orbitron',monospace;font-size:1rem;font-weight:700;
           letter-spacing:.2em;padding:.9rem 3rem;
           background:transparent;border:2px solid var(--green);color:var(--green);
           cursor:pointer;position:relative;overflow:hidden;transition:all .3s;
           clip-path:polygon(8px 0%,100% 0%,calc(100% - 8px) 100%,0% 100%)}
.btn-start::before{content:'';position:absolute;inset:0;background:var(--green);
                   transform:translateX(-100%);transition:.3s;z-index:-1}
.btn-start:hover{color:var(--bg0);transform:translateY(-2px)}
.btn-start:hover::before{transform:translateX(0)}
.scan-line{position:absolute;width:100%;height:2px;background:linear-gradient(90deg,
           transparent,rgba(0,255,136,.4),transparent);
           animation:scan 4s linear infinite;pointer-events:none}
@keyframes scan{0%{top:-2px}100%{top:100%}}

/* ── TEAM SELECT ── */
#s-team{background:var(--bg0)}
.page-title{font-family:'Orbitron',monospace;font-size:1.6rem;font-weight:700;
            color:var(--green);letter-spacing:.15em;margin-bottom:.3rem;text-align:center}
.page-sub{font-family:'Share Tech Mono',monospace;font-size:.8rem;color:#5a8090;
          letter-spacing:.15em;margin-bottom:2.5rem;text-align:center}
.team-grid{display:grid;grid-template-columns:1fr 1fr;gap:2rem;max-width:750px;width:90%}
.team-card{background:var(--bg1);border:1px solid var(--gray);padding:2rem;
           cursor:pointer;transition:all .3s;text-align:center;
           clip-path:polygon(12px 0%,100% 0%,calc(100% - 12px) 100%,0% 100%)}
.team-card:hover{border-color:var(--green);transform:translateY(-4px);
                 box-shadow:0 8px 30px rgba(0,255,136,.15)}
.team-card.selected{border-color:var(--green);background:rgba(0,255,136,.08)}
.team-flag{font-size:3.5rem;margin-bottom:.8rem}
.team-name{font-family:'Orbitron',monospace;font-size:1rem;font-weight:700;
           letter-spacing:.1em;margin-bottom:.4rem}
.team-role{font-family:'Share Tech Mono',monospace;font-size:.75rem;
           color:var(--blue);letter-spacing:.1em;margin-bottom:.8rem}
.team-desc{font-size:.85rem;color:#8ab0c0;line-height:1.4}
.btn-next{font-family:'Orbitron',monospace;font-size:.85rem;font-weight:700;
          letter-spacing:.15em;padding:.7rem 2.5rem;margin-top:2rem;
          background:var(--green2);border:none;color:var(--bg0);
          cursor:pointer;clip-path:polygon(8px 0%,100% 0%,calc(100% - 8px) 100%,0% 100%);
          transition:all .25s}
.btn-next:hover{background:var(--green);transform:translateY(-2px)}
.btn-next:disabled{opacity:.3;cursor:not-allowed;transform:none}

/* ── WEAPON SELECT ── */
#s-weapon{background:var(--bg0)}
.wpn-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));
          gap:1rem;max-width:900px;width:92%;margin-bottom:1.5rem}
.wpn-card{background:var(--bg1);border:1px solid var(--gray);padding:1.2rem;
          cursor:pointer;transition:all .25s;text-align:center;
          clip-path:polygon(8px 0%,100% 0%,calc(100% - 8px) 100%,0% 100%)}
.wpn-card:hover{border-color:var(--orange);transform:translateY(-3px)}
.wpn-card.selected{border-color:var(--orange) !important;
                   background:rgba(255,136,0,.08)}
.wpn-icon{font-size:2rem;margin-bottom:.5rem}
.wpn-name{font-family:'Orbitron',monospace;font-size:.72rem;font-weight:700;
          letter-spacing:.05em;margin-bottom:.6rem;line-height:1.2}
.wpn-stats{font-family:'Share Tech Mono',monospace;font-size:.68rem;
           color:#7ab0c0;text-align:left}
.wpn-stat{display:flex;justify-content:space-between;gap:.5rem;margin-bottom:.25rem}
.wpn-stat span:last-child{color:var(--orange)}
.wpn-desc{font-size:.78rem;color:#8ab0c0;line-height:1.3;margin-top:.5rem;
          max-width:820px;text-align:center;padding:0 1rem}

/* ── SIMULATION ── */
#s-sim{background:var(--bg0);flex-direction:row;align-items:stretch;
       justify-content:flex-start;padding:0}
.sim-left{flex:1;display:flex;flex-direction:column;min-width:0}
.sim-header{display:flex;align-items:center;justify-content:space-between;
            padding:.5rem 1rem;background:var(--bg1);
            border-bottom:1px solid var(--border);flex-shrink:0}
.sim-header-title{font-family:'Orbitron',monospace;font-size:.85rem;font-weight:700;
                  color:var(--green);letter-spacing:.15em}
.hud-stats{display:flex;gap:1.5rem;font-family:'Share Tech Mono',monospace;font-size:.75rem}
.hud-stat{color:#5a8090}
.hud-stat span{color:var(--green)}
#battlefield{width:100%;flex:1;display:block;cursor:crosshair}
.sim-footer{display:flex;align-items:center;gap:1rem;padding:.6rem 1rem;
            background:var(--bg1);border-top:1px solid var(--border);flex-shrink:0;
            flex-wrap:wrap}
.btn-fire{font-family:'Orbitron',monospace;font-size:.85rem;font-weight:700;
          letter-spacing:.12em;padding:.6rem 1.6rem;
          background:var(--red);border:none;color:#fff;
          cursor:pointer;clip-path:polygon(6px 0%,100% 0%,calc(100% - 6px) 100%,0% 100%);
          transition:all .25s;flex-shrink:0}
.btn-fire:hover{background:#ff4466;transform:translateY(-1px)}
.btn-fire:disabled{opacity:.35;cursor:not-allowed;transform:none}
.btn-ctrl{font-family:'Share Tech Mono',monospace;font-size:.75rem;
          padding:.5rem 1rem;background:transparent;border:1px solid var(--gray);
          color:#7ab0c0;cursor:pointer;transition:all .2s;flex-shrink:0}
.btn-ctrl:hover{border-color:var(--blue);color:var(--blue)}
.btn-ctrl.active{border-color:var(--yellow);color:var(--yellow)}
.footer-info{font-family:'Share Tech Mono',monospace;font-size:.72rem;
             color:#3a6070;margin-left:auto}

/* ── ALGORITHM PANEL ── */
.algo-panel{width:300px;min-width:300px;background:var(--bg1);
            border-left:1px solid var(--border);
            display:flex;flex-direction:column;overflow:hidden}
.algo-title{font-family:'Orbitron',monospace;font-size:.75rem;font-weight:700;
            color:var(--green);letter-spacing:.15em;
            padding:.6rem 1rem;border-bottom:1px solid var(--border);flex-shrink:0}
.algo-steps{flex:1;overflow-y:auto;padding:.5rem}
.algo-steps::-webkit-scrollbar{width:4px}
.algo-steps::-webkit-scrollbar-thumb{background:var(--gray);border-radius:2px}

.step-card{border:1px solid var(--gray);margin-bottom:.5rem;
           transition:border-color .3s,background .3s;
           clip-path:polygon(6px 0%,100% 0%,calc(100% - 6px) 100%,0% 100%)}
.step-card.active{border-color:var(--yellow);background:rgba(255,204,0,.05)}
.step-card.done{border-color:var(--green);background:rgba(0,255,136,.04)}
.step-card.fail{border-color:var(--red);background:rgba(255,34,68,.05)}

.step-hdr{display:flex;align-items:center;gap:.5rem;padding:.5rem .7rem;
          cursor:pointer}
.step-num{font-family:'Orbitron',monospace;font-size:.65rem;font-weight:700;
          color:var(--gray);min-width:1.4rem}
.step-dot{width:8px;height:8px;border-radius:50%;background:var(--gray);
          flex-shrink:0;transition:background .3s}
.step-card.active .step-dot{background:var(--yellow);
  box-shadow:0 0 8px var(--yellow);animation:blink .8s infinite}
.step-card.done .step-dot{background:var(--green)}
.step-card.fail .step-dot{background:var(--red)}
@keyframes blink{0%,100%{opacity:1}50%{opacity:.3}}
.step-name{font-family:'Share Tech Mono',monospace;font-size:.72rem;
           letter-spacing:.05em;flex:1}
.step-card.active .step-name{color:var(--yellow)}
.step-card.done .step-name{color:var(--green)}
.step-body{padding:0 .7rem .7rem;display:none}
.step-card.active .step-body,
.step-card.done .step-body,
.step-card.fail .step-body{display:block}
.step-comp{font-size:.7rem;color:var(--blue);margin-bottom:.4rem;
           font-family:'Share Tech Mono',monospace}
.step-fields{font-family:'Share Tech Mono',monospace;font-size:.65rem;
             background:rgba(0,0,0,.4);padding:.4rem .5rem;margin-bottom:.4rem}
.sf-row{display:flex;justify-content:space-between;gap:.3rem;
        padding:.1rem 0;border-bottom:1px solid rgba(255,255,255,.04)}
.sf-label{color:#5a8090;flex:1;white-space:nowrap}
.sf-val{color:#c0d8e0;flex:1;text-align:right;word-break:break-all}
.step-formula{font-family:'Share Tech Mono',monospace;font-size:.65rem;
              color:var(--blue2);background:rgba(79,195,247,.08);
              padding:.3rem .5rem;margin-bottom:.4rem;font-style:italic}
.step-alert{font-size:.7rem;font-weight:700;padding:.3rem .5rem;margin-bottom:.35rem;
            border-left:3px solid var(--yellow)}
.step-card.done .step-alert{border-color:var(--green)}
.step-card.fail .step-alert{border-color:var(--red)}
.step-plain{font-size:.72rem;color:#7ab0c0;line-height:1.45;
            padding:.3rem .5rem;border-top:1px solid rgba(255,255,255,.06)}

/* ── RESULT OVERLAY ── */
#result-overlay{position:fixed;inset:0;z-index:50;
                display:flex;align-items:center;justify-content:center;
                background:rgba(0,0,0,.7);backdrop-filter:blur(6px);
                opacity:0;pointer-events:none;transition:opacity .5s}
#result-overlay.show{opacity:1;pointer-events:all}
.result-box{background:var(--bg1);border:2px solid var(--green);
            padding:2.5rem 3rem;text-align:center;max-width:480px;
            clip-path:polygon(16px 0%,100% 0%,calc(100% - 16px) 100%,0% 100%)}
.result-box.fail{border-color:var(--red)}
.result-icon{font-size:4rem;margin-bottom:.8rem;
             animation:pop .5s cubic-bezier(.175,.885,.32,1.275) forwards}
@keyframes pop{0%{transform:scale(0)}100%{transform:scale(1)}}
.result-title{font-family:'Orbitron',monospace;font-size:1.6rem;font-weight:900;
              letter-spacing:.1em;margin-bottom:.5rem}
.result-body{font-size:.95rem;color:#9ac8d8;line-height:1.5;margin-bottom:1.5rem}
.result-track{font-family:'Share Tech Mono',monospace;font-size:.75rem;
              color:var(--gray);margin-bottom:1.5rem}
.btn-again{font-family:'Orbitron',monospace;font-size:.8rem;font-weight:700;
           letter-spacing:.1em;padding:.6rem 1.8rem;
           background:transparent;border:2px solid var(--green);color:var(--green);
           cursor:pointer;clip-path:polygon(8px 0%,100% 0%,calc(100% - 8px) 100%,0% 100%);
           transition:all .25s;margin:0 .4rem}
.btn-again:hover{background:var(--green);color:var(--bg0)}
.btn-again.sec{border-color:var(--blue);color:var(--blue)}
.btn-again.sec:hover{background:var(--blue);color:var(--bg0)}
</style>
</head>
<body>

<!-- ░░░ WELCOME SCREEN ░░░ -->
<div id="s-welcome" class="screen">
  <canvas id="starfield"></canvas>
  <div class="scan-line"></div>
  <div class="w-content">
    <div class="w-dome">🛡️</div>
    <h1 class="w-title">Welcome to the World<br>of Iron Dome</h1>
    <p class="w-sub">EDUCATIONAL DEFENSE SIMULATION &nbsp;|&nbsp; v2.0</p>
    <div class="w-chips">
      <div class="chip">⬡ EL/M-2084 AESA RADAR</div>
      <div class="chip">⬡ BMC² ALGORITHM</div>
      <div class="chip">⬡ KALMAN FILTER</div>
      <div class="chip">⬡ TAMIR INTERCEPTOR</div>
      <div class="chip">⬡ PROPORTIONAL NAVIGATION</div>
    </div>
    <button class="btn-start" onclick="showScreen('s-team')">BEGIN SIMULATION ▶</button>
  </div>
</div>

<!-- ░░░ TEAM SELECT SCREEN ░░░ -->
<div id="s-team" class="screen hidden">
  <p class="page-title">SELECT YOUR ROLE</p>
  <p class="page-sub">CHOOSE A SIDE TO UNDERSTAND BOTH PERSPECTIVES</p>
  <div class="team-grid">
    <div class="team-card" id="tc-israel" onclick="selectTeam('israel')">
      <div class="team-flag">🇮🇱</div>
      <div class="team-name" style="color:#4fc3f7">ISRAEL — DEFENDER</div>
      <div class="team-role">IRON DOME OPERATOR</div>
      <div class="team-desc">You control the Iron Dome battery. Watch the radar, trust the BMC² algorithm, and intercept incoming threats before they reach civilians.</div>
    </div>
    <div class="team-card" id="tc-attacker" onclick="selectTeam('attacker')">
      <div class="team-flag">🎯</div>
      <div class="team-name" style="color:#ff6644">ATTACKER — ADVERSARY</div>
      <div class="team-role">THREAT LAUNCHER</div>
      <div class="team-desc">You launch the threat. Understand what Iron Dome detects, how it calculates your trajectory, and why it almost always wins.</div>
    </div>
  </div>
  <button class="btn-next" id="btn-team-next" disabled onclick="showScreen('s-weapon')">SELECT WEAPON →</button>
</div>

<!-- ░░░ WEAPON SELECT SCREEN ░░░ -->
<div id="s-weapon" class="screen hidden">
  <p class="page-title">SELECT INCOMING THREAT</p>
  <p class="page-sub">IRON DOME IS DESIGNED TO INTERCEPT ALL OF THESE</p>
  <div class="wpn-grid" id="wpn-grid"></div>
  <p class="wpn-desc" id="wpn-desc">Hover a weapon to see details</p>
  <button class="btn-next" id="btn-wpn-next" disabled onclick="initSim()">LAUNCH SIMULATION →</button>
</div>

<!-- ░░░ SIMULATION SCREEN ░░░ -->
<div id="s-sim" class="screen hidden">
  <div class="sim-left">
    <div class="sim-header">
      <div class="sim-header-title">⬡ IRON DOME — LIVE INTERCEPT SIMULATION</div>
      <div class="hud-stats">
        <div class="hud-stat">LAUNCHED <span id="stat-fired">0</span></div>
        <div class="hud-stat">INTERCEPTED <span id="stat-int">0</span></div>
        <div class="hud-stat">SUCCESS <span id="stat-rate">—</span></div>
        <div class="hud-stat" id="track-display" style="color:var(--yellow)"></div>
      </div>
    </div>
    <canvas id="battlefield"></canvas>
    <div class="sim-footer">
      <button class="btn-fire" id="btn-fire" onclick="fireWeapon()">⚡ FIRE THREAT</button>
      <button class="btn-ctrl" id="btn-slow" onclick="toggleSlow()">🐢 SLOW MOTION</button>
      <button class="btn-ctrl" onclick="showScreen('s-weapon')">◀ CHANGE WEAPON</button>
      <button class="btn-ctrl" onclick="showScreen('s-welcome')">⌂ MENU</button>
      <div class="footer-info" id="footer-info">Select weapon and press FIRE THREAT to begin</div>
    </div>
  </div>
  <div class="algo-panel">
    <div class="algo-title">⬡ ALGORITHM PIPELINE</div>
    <div class="algo-steps" id="algo-steps"></div>
  </div>
</div>

<!-- ░░░ RESULT OVERLAY ░░░ -->
<div id="result-overlay">
  <div class="result-box" id="result-box">
    <div class="result-icon" id="res-icon"></div>
    <div class="result-title" id="res-title"></div>
    <div class="result-body" id="res-body"></div>
    <div class="result-track" id="res-track"></div>
    <button class="btn-again" onclick="closeResult();fireWeapon()">🔁 FIRE AGAIN</button>
    <button class="btn-again sec" onclick="closeResult()">📊 VIEW STATS</button>
  </div>
</div>

<script>
/* ─────────────────────────────────────────────────────────────
   STATE
───────────────────────────────────────────────────────────── */
const G = {
  team: null, weapon: null, data: null,
  stats: { fired:0, intercepted:0 },
  slowMo: false,
  animId: null,
  phase: 0,      // 0=idle 1=rocket-flight 2=tamir-flight 3=explode 4=done
  frame: 0,
  // Rocket
  rktT: 0,       // 0..1 progress along trajectory
  rktActive: false, rktTrail: [],
  // Tamir
  tamT: 0,       rktAtLaunch: null,
  tamActive: false, tamTrail: [],
  // Intercept
  interceptPt: null, explodeFrame: 0,
  explodeActive: false, explodeSuccess: false,
  particles: [],
  // Radar
  radarAngle: 0, radarPing: 0,
  // Steps timing (frame numbers to activate each step)
  stepFrames: [0,0,0,0,0,0],
  stepsData: null,
  stepsDone: [false,false,false,false,false,false]
};

/* ─────────────────────────────────────────────────────────────
   SCREEN NAVIGATION
───────────────────────────────────────────────────────────── */
function showScreen(id) {
  document.querySelectorAll('.screen').forEach(s => s.classList.add('hidden'));
  document.getElementById(id).classList.remove('hidden');
  if (id === 's-sim') resizeCanvas();
  if (id === 's-welcome') initStarfield();
}

function selectTeam(t) {
  G.team = t;
  document.querySelectorAll('.team-card').forEach(c => c.classList.remove('selected'));
  document.getElementById('tc-' + t).classList.add('selected');
  document.getElementById('btn-team-next').disabled = false;
}

/* ─────────────────────────────────────────────────────────────
   WEAPON SELECT
───────────────────────────────────────────────────────────── */
async function buildWeaponGrid() {
  const res  = await fetch('/api/weapons');
  const wpns = await res.json();
  const grid = document.getElementById('wpn-grid');
  const desc = document.getElementById('wpn-desc');
  grid.innerHTML = '';
  wpns.forEach(w => {
    const d = document.createElement('div');
    d.className = 'wpn-card';
    d.id = 'wc-' + w.id;
    d.innerHTML = `
      <div class="wpn-icon">${w.icon}</div>
      <div class="wpn-name">${w.name}</div>
      <div class="wpn-stats">
        <div class="wpn-stat"><span>Range</span><span>${w.range_km} km</span></div>
        <div class="wpn-stat"><span>Speed</span><span>${w.velocity_ms} m/s</span></div>
        <div class="wpn-stat"><span>Warhead</span><span>${w.warhead_kg} kg</span></div>
      </div>`;
    d.onmouseenter = () => desc.innerHTML =
      `<b style="color:var(--orange)">${w.name}</b> — ${w.desc}<br>
       <span style="color:#5a8090;font-size:.72rem">📌 ${w.fun_fact}</span>`;
    d.onclick = () => {
      G.weapon = w;
      document.querySelectorAll('.wpn-card').forEach(c => c.classList.remove('selected'));
      d.classList.add('selected');
      document.getElementById('btn-wpn-next').disabled = false;
    };
    grid.appendChild(d);
  });
}

/* call buildWeaponGrid when team screen goes away */
document.getElementById('btn-team-next').addEventListener('click', buildWeaponGrid);

/* ─────────────────────────────────────────────────────────────
   SIMULATION INIT
───────────────────────────────────────────────────────────── */
function initSim() {
  showScreen('s-sim');
  buildAlgoPanel();
  startIdleLoop();
}

/* ─────────────────────────────────────────────────────────────
   CANVAS
───────────────────────────────────────────────────────────── */
let CV, CTX, CW, CH;
function resizeCanvas() {
  const el = document.querySelector('.sim-left');
  CV  = document.getElementById('battlefield');
  CTX = CV.getContext('2d');
  CW  = el.clientWidth;
  CH  = window.innerHeight - 44 - 52; // minus header/footer
  CV.width  = CW;
  CV.height = CH;
}
window.addEventListener('resize', () => { if (CV) resizeCanvas(); });

/* ── layout helpers ── */
const L = {
  get gnd()  { return CH * 0.82 },          // ground y
  get lnchX(){ return CW * 0.09 },          // attack launch x
  get lnchY(){ return L.gnd - 20 },
  get batX() { return CW * 0.82 },          // Iron Dome battery x
  get batY() { return L.gnd - 15 },
  get radX() { return CW * 0.80 },          // radar dish x
  get radY() { return L.gnd - 70 },
  get tgtX() { return CW * 0.90 },          // rocket target x
  get tgtY() { return L.gnd - 5 },
  get skyTop(){ return CH * 0.0 },
};

function rktPos(t) {
  const h  = G.weapon ? G.weapon.arc_height : 0.27;
  const x  = L.lnchX + t * (L.tgtX - L.lnchX);
  const y  = L.gnd   - CH * h * 4 * t * (1 - t);
  return {x, y};
}

function tamPos(t) {
  const ip = G.interceptPt;
  if (!ip) return {x: L.batX, y: L.batY};
  const sx = L.batX, sy = L.batY - 20;
  // slight proportional-nav curve
  const x = sx + t * (ip.x - sx);
  const raw_y = sy + t * (ip.y - sy);
  const pn_dev = -CH * 0.06 * Math.sin(t * Math.PI) * (1 - t);
  return {x, y: raw_y + pn_dev};
}

/* ─────────────────────────────────────────────────────────────
   DRAWING
───────────────────────────────────────────────────────────── */
function drawBG() {
  // Sky
  const sky = CTX.createLinearGradient(0,0,0,L.gnd);
  sky.addColorStop(0,'#010a1a');
  sky.addColorStop(.6,'#071e36');
  sky.addColorStop(1,'#0f3050');
  CTX.fillStyle = sky;
  CTX.fillRect(0,0,CW,L.gnd);
  // Left territory (attack side) – sandy
  const snd = CTX.createLinearGradient(0,L.gnd,0,CH);
  snd.addColorStop(0,'#6a4c22');
  snd.addColorStop(1,'#3d2c10');
  CTX.fillStyle = snd;
  CTX.fillRect(0,L.gnd,CW*0.5,CH - L.gnd);
  // Right territory (Israel) – green
  const grn = CTX.createLinearGradient(0,L.gnd,0,CH);
  grn.addColorStop(0,'#1e5c1e');
  grn.addColorStop(1,'#0d2e0d');
  CTX.fillStyle = grn;
  CTX.fillRect(CW*0.5,L.gnd,CW,CH - L.gnd);
  // Dividing line (border)
  CTX.strokeStyle = 'rgba(255,200,0,.3)';
  CTX.setLineDash([6,6]);
  CTX.lineWidth = 1;
  CTX.beginPath(); CTX.moveTo(CW*0.5,0); CTX.lineTo(CW*0.5,L.gnd); CTX.stroke();
  CTX.setLineDash([]);
  // Labels
  CTX.font = '11px "Share Tech Mono"';
  CTX.fillStyle = 'rgba(255,200,0,.35)';
  CTX.fillText('ATTACK TERRITORY', CW*0.04, L.gnd - 8);
  CTX.fillStyle = 'rgba(79,195,247,.35)';
  CTX.fillText('DEFENDED ZONE', CW*0.52, L.gnd - 8);
}

function drawCity() {
  const bldgs = [
    {x:.55,w:.03,h:.14},{x:.59,w:.025,h:.22},{x:.63,w:.03,h:.17},
    {x:.67,w:.025,h:.25},{x:.71,w:.035,h:.13},{x:.75,w:.025,h:.19},
    {x:.84,w:.03,h:.15},{x:.88,w:.025,h:.11}
  ];
  bldgs.forEach(b => {
    const bx = CW*b.x, bw = CW*b.w, bh = CH*b.h;
    const by = L.gnd - bh;
    CTX.fillStyle = '#1a3040';
    CTX.fillRect(bx,by,bw,bh);
    CTX.strokeStyle = 'rgba(79,195,247,.2)';
    CTX.lineWidth = .5;
    CTX.strokeRect(bx,by,bw,bh);
    // Windows
    for (let r=0; r<Math.floor(bh/14); r++) {
      for (let c=0; c<Math.floor(bw/8); c++) {
        if (Math.random() > 0.45) {
          CTX.fillStyle = `rgba(255,220,100,${Math.random()*.5+.2})`;
          CTX.fillRect(bx+c*8+2, by+r*14+3, 4, 6);
        }
      }
    }
  });
}

function drawLaunchSite() {
  const x = L.lnchX, y = L.gnd;
  // Truck body
  CTX.fillStyle = '#5a4020';
  CTX.fillRect(x-22,y-18,44,18);
  // Launcher tube (angled up-right)
  CTX.save(); CTX.translate(x, y-18);
  CTX.rotate(-Math.PI/4);
  CTX.fillStyle = '#8a6040';
  CTX.fillRect(-3,-28,6,28);
  CTX.restore();
  // Wheels
  CTX.fillStyle = '#222';
  [-14,14].forEach(ox => {
    CTX.beginPath();
    CTX.arc(x+ox, y-2, 6, 0, Math.PI*2);
    CTX.fill();
  });
  CTX.font = '9px "Share Tech Mono"';
  CTX.fillStyle = 'rgba(255,100,50,.5)';
  CTX.fillText('LAUNCH SITE', x-26, y+14);
}

function drawIronDome() {
  const x = L.batX, y = L.batY;
  // Base truck
  CTX.fillStyle = '#1e3a1e';
  CTX.fillRect(x-35,y-20,70,20);
  // Launcher tubes (3 tubes angled ~50°)
  for (let i=-1; i<=1; i++) {
    CTX.save(); CTX.translate(x + i*10, y-20);
    CTX.rotate(-Math.PI*0.55);
    CTX.fillStyle = '#2e6a2e';
    CTX.fillRect(-3,-26,6,26);
    CTX.fillStyle = 'rgba(0,255,136,.15)';
    CTX.fillRect(-3,-26,6,2);
    CTX.restore();
  }
  // Tamir missiles in tubes
  CTX.fillStyle = '#4fc3f7';
  [-10,0,10].forEach(ox => {
    CTX.save(); CTX.translate(x+ox, y-20);
    CTX.rotate(-Math.PI*0.55);
    CTX.fillRect(-1.5,-22,3,8);
    CTX.restore();
  });
  // Wheels
  CTX.fillStyle = '#111';
  [-22,22].forEach(ox => {
    CTX.beginPath(); CTX.arc(x+ox,y-2,7,0,Math.PI*2); CTX.fill();
  });
  // Labels
  CTX.font = '9px "Share Tech Mono"';
  CTX.fillStyle = 'rgba(0,255,136,.6)';
  CTX.fillText('IRON DOME', x-26, y+14);
  CTX.fillStyle = 'rgba(0,255,136,.35)';
  CTX.fillText('BATTERY', x-17, y+25);
}

function drawRadar() {
  const rx = L.radX, ry = L.radY;
  // Pole
  CTX.strokeStyle = '#2a4a2a';
  CTX.lineWidth = 3;
  CTX.beginPath(); CTX.moveTo(rx,ry+4); CTX.lineTo(rx,ry+55); CTX.stroke();
  // Dish
  CTX.save(); CTX.translate(rx, ry);
  CTX.fillStyle = '#2a5a2a';
  CTX.beginPath();
  CTX.ellipse(0,0,18,9,0,Math.PI,Math.PI*2);
  CTX.fill();
  CTX.strokeStyle = 'rgba(0,255,136,.4)'; CTX.lineWidth=1;
  CTX.stroke();
  CTX.restore();
  // Rotating sweep
  CTX.save(); CTX.translate(rx, ry);
  CTX.rotate(G.radarAngle);
  const rad = Math.min(CW, CH) * 0.45;
  const grad = CTX.createConicalGradient ? null : null;
  // Sweep sector
  CTX.beginPath();
  CTX.moveTo(0,0);
  CTX.arc(0,0,rad,-0.25,0.25);
  CTX.closePath();
  const sweepGrad = CTX.createRadialGradient(0,0,0,0,0,rad);
  sweepGrad.addColorStop(0,'rgba(0,255,65,.25)');
  sweepGrad.addColorStop(.7,'rgba(0,255,65,.08)');
  sweepGrad.addColorStop(1,'rgba(0,255,65,0)');
  CTX.fillStyle = sweepGrad;
  CTX.fill();
  // Sweep line
  CTX.strokeStyle = 'rgba(0,255,65,.8)';
  CTX.lineWidth = 1.5;
  CTX.beginPath(); CTX.moveTo(0,0); CTX.lineTo(rad,0); CTX.stroke();
  CTX.restore();
  // Range rings
  [0.15,0.30,0.45].forEach(f => {
    CTX.beginPath();
    CTX.arc(rx, ry, Math.min(CW,CH)*f, 0, Math.PI*2);
    CTX.strokeStyle = 'rgba(0,255,65,.07)';
    CTX.lineWidth = .8;
    CTX.stroke();
  });
  // Radar ping flash
  if (G.radarPing > 0) {
    CTX.beginPath();
    CTX.arc(rx, ry, Math.min(CW,CH)*0.45*(1-G.radarPing/40), 0, Math.PI*2);
    CTX.strokeStyle = `rgba(0,255,136,${G.radarPing/40})`;
    CTX.lineWidth = 2;
    CTX.stroke();
    G.radarPing--;
  }
}

function drawRocket() {
  if (!G.rktActive) return;
  const pos = rktPos(G.rktT);
  const col = G.weapon ? G.weapon.color : '#ff4455';
  // Trail
  G.rktTrail.push({...pos, a:1});
  if (G.rktTrail.length > 40) G.rktTrail.shift();
  G.rktTrail.forEach((p,i) => {
    const a = (i/G.rktTrail.length)*0.6;
    CTX.beginPath(); CTX.arc(p.x,p.y,2.5,0,Math.PI*2);
    CTX.fillStyle = `rgba(255,160,60,${a})`; CTX.fill();
  });
  // Body
  CTX.save(); CTX.translate(pos.x, pos.y);
  const dx = pos.x - (G.rktTrail.length>1 ? G.rktTrail[G.rktTrail.length-2].x : pos.x-1);
  const dy = pos.y - (G.rktTrail.length>1 ? G.rktTrail[G.rktTrail.length-2].y : 0);
  CTX.rotate(Math.atan2(dy,dx));
  CTX.fillStyle = col;
  CTX.beginPath(); CTX.moveTo(10,0); CTX.lineTo(-5,4); CTX.lineTo(-5,-4); CTX.closePath(); CTX.fill();
  CTX.fillStyle = 'rgba(255,200,80,.8)';
  CTX.beginPath(); CTX.ellipse(-8,0,6,2.5,0,0,Math.PI*2); CTX.fill();
  CTX.restore();
  // Glow
  CTX.beginPath(); CTX.arc(pos.x,pos.y,8,0,Math.PI*2);
  CTX.fillStyle = `rgba(255,80,60,.18)`; CTX.fill();
}

function drawTamir() {
  if (!G.tamActive) return;
  const pos = tamPos(G.tamT);
  // PN guidance line (LOS to rocket)
  if (G.rktActive) {
    const rp = rktPos(G.rktT);
    CTX.setLineDash([4,8]);
    CTX.strokeStyle = 'rgba(79,195,247,.25)'; CTX.lineWidth=1;
    CTX.beginPath(); CTX.moveTo(pos.x,pos.y); CTX.lineTo(rp.x,rp.y); CTX.stroke();
    CTX.setLineDash([]);
    // Lateral acceleration arrow (PN visualization)
    if (G.tamT > 0.1 && G.tamT < 0.9) {
      const midX = (pos.x+rp.x)/2, midY = (pos.y+rp.y)/2;
      const perp = Math.sin(G.tamT*Math.PI*3)*8;
      CTX.fillStyle = 'rgba(79,195,247,.5)';
      CTX.beginPath(); CTX.arc(midX, midY+perp, 3, 0, Math.PI*2); CTX.fill();
    }
  }
  // Trail
  G.tamTrail.push({...pos});
  if (G.tamTrail.length > 35) G.tamTrail.shift();
  G.tamTrail.forEach((p,i) => {
    const a = (i/G.tamTrail.length)*0.7;
    CTX.beginPath(); CTX.arc(p.x,p.y,2,0,Math.PI*2);
    CTX.fillStyle = `rgba(79,195,247,${a})`; CTX.fill();
  });
  // Body
  CTX.save(); CTX.translate(pos.x, pos.y);
  const prev = G.tamTrail.length>1 ? G.tamTrail[G.tamTrail.length-2] : {x:pos.x-1, y:pos.y};
  CTX.rotate(Math.atan2(pos.y-prev.y, pos.x-prev.x));
  CTX.fillStyle = '#4fc3f7';
  CTX.beginPath(); CTX.moveTo(10,0); CTX.lineTo(-4,3.5); CTX.lineTo(-4,-3.5); CTX.closePath(); CTX.fill();
  CTX.fillStyle = 'rgba(150,230,255,.7)';
  CTX.beginPath(); CTX.ellipse(-6,0,5,2,0,0,Math.PI*2); CTX.fill();
  CTX.restore();
  // Blue glow
  CTX.beginPath(); CTX.arc(pos.x,pos.y,10,0,Math.PI*2);
  CTX.fillStyle = 'rgba(79,195,247,.15)'; CTX.fill();
  // Lethal radius ring (terminal phase)
  if (G.tamT > 0.7) {
    CTX.beginPath();
    CTX.arc(pos.x,pos.y,20*(1-G.tamT)*5,0,Math.PI*2);
    CTX.strokeStyle = 'rgba(79,195,247,.3)'; CTX.lineWidth=1; CTX.stroke();
  }
}

function drawExplosion() {
  if (!G.explodeActive) return;
  const ip = G.interceptPt;
  G.explodeFrame++;
  const ef = G.explodeFrame;
  const maxF = 60;
  if (ef > maxF) { G.explodeActive = false; return; }
  const t = ef / maxF;
  if (G.explodeSuccess) {
    // Ring expand
    CTX.beginPath();
    CTX.arc(ip.x,ip.y,ef*2.5,0,Math.PI*2);
    CTX.strokeStyle = `rgba(255,220,80,${1-t})`; CTX.lineWidth=3; CTX.stroke();
    CTX.beginPath(); CTX.arc(ip.x,ip.y,ef*1.2,0,Math.PI*2);
    CTX.fillStyle = `rgba(255,180,60,${(1-t)*0.3})`; CTX.fill();
    // Particles
    if (ef < 25) {
      for (let i=0;i<3;i++) {
        const ang = Math.random()*Math.PI*2;
        const spd = Math.random()*3+1;
        G.particles.push({x:ip.x,y:ip.y,vx:Math.cos(ang)*spd,vy:Math.sin(ang)*spd,life:30});
      }
    }
    G.particles = G.particles.filter(p => p.life-->0);
    G.particles.forEach(p => {
      p.x+=p.vx; p.y+=p.vy; p.vy+=0.1;
      CTX.beginPath(); CTX.arc(p.x,p.y,2,0,Math.PI*2);
      CTX.fillStyle = `rgba(255,200,80,${p.life/30})`; CTX.fill();
    });
    // INTERCEPT text
    if (ef > 10 && ef < 45) {
      CTX.font = `bold ${12+ef/4}px "Orbitron"`;
      CTX.fillStyle = `rgba(0,255,136,${1-t})`;
      CTX.textAlign = 'center';
      CTX.fillText('INTERCEPTED!', ip.x, ip.y - 30 - ef*0.3);
      CTX.textAlign = 'left';
    }
  } else {
    // Miss — just small smoke puff on missile
    CTX.beginPath(); CTX.arc(ip.x,ip.y,ef*0.8,0,Math.PI*2);
    CTX.fillStyle = `rgba(150,150,150,${(1-t)*0.4})`; CTX.fill();
  }
}

function drawHUD() {
  // Mini radar display (bottom-left corner)
  const mx=60, my=CH-55, mr=40;
  CTX.beginPath(); CTX.arc(mx,my,mr,0,Math.PI*2);
  CTX.fillStyle='rgba(0,0,0,.5)'; CTX.fill();
  CTX.strokeStyle='rgba(0,255,65,.3)'; CTX.lineWidth=1; CTX.stroke();
  // Radar sweep on mini
  CTX.save(); CTX.beginPath(); CTX.arc(mx,my,mr,0,Math.PI*2); CTX.clip();
  CTX.save(); CTX.translate(mx,my); CTX.rotate(G.radarAngle);
  CTX.beginPath(); CTX.moveTo(0,0); CTX.lineTo(mr,0);
  CTX.strokeStyle='rgba(0,255,65,.7)'; CTX.lineWidth=1.5; CTX.stroke();
  CTX.restore();
  [.4,.7,1].forEach(f => {
    CTX.beginPath(); CTX.arc(mx,my,mr*f,0,Math.PI*2);
    CTX.strokeStyle='rgba(0,255,65,.15)'; CTX.lineWidth=.5; CTX.stroke();
  });
  // Threat blip
  if (G.rktActive) {
    const rp = rktPos(G.rktT);
    const bx = mx + (rp.x - L.radX)/CW*mr*1.8;
    const by = my + (rp.y - L.radY)/CH*mr*1.8;
    CTX.beginPath(); CTX.arc(bx,by,3,0,Math.PI*2);
    CTX.fillStyle='rgba(255,60,60,.9)'; CTX.fill();
  }
  CTX.restore();
  CTX.font='8px "Share Tech Mono"';
  CTX.fillStyle='rgba(0,255,65,.4)';
  CTX.fillText('RADAR',mx-13,my+mr+10);

  // Weapon info (bottom bar overlay)
  if (G.weapon) {
    CTX.font='10px "Share Tech Mono"';
    CTX.fillStyle='rgba(255,136,0,.5)';
    CTX.fillText(`THREAT: ${G.weapon.name}  |  ${G.weapon.range_km}km  |  ${G.weapon.velocity_ms}m/s  |  ${G.weapon.warhead_kg}kg warhead`, 110, CH-10);
  }
}

/* ─────────────────────────────────────────────────────────────
   IDLE ANIMATION LOOP (radar always spinning)
───────────────────────────────────────────────────────────── */
function startIdleLoop() {
  if (G.animId) cancelAnimationFrame(G.animId);
  function loop() {
    if (!CV) { G.animId = requestAnimationFrame(loop); return; }
    CTX.clearRect(0,0,CW,CH);
    drawBG(); drawCity(); drawLaunchSite(); drawIronDome(); drawRadar();
    drawRocket(); drawTamir(); drawExplosion(); drawHUD();
    G.radarAngle += (G.slowMo ? 0.008 : 0.016);
    if (G.phase > 0) updateAnim();
    G.animId = requestAnimationFrame(loop);
  }
  G.animId = requestAnimationFrame(loop);
}

/* ─────────────────────────────────────────────────────────────
   FIRE!
───────────────────────────────────────────────────────────── */
async function fireWeapon() {
  if (!G.weapon) return;
  document.getElementById('btn-fire').disabled = true;
  document.getElementById('footer-info').textContent = 'Launching threat...';

  // Fetch algorithm data from backend
  const res  = await fetch('/api/simulate', {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({weapon: G.weapon.id, team: G.team})
  });
  G.data = await res.json();
  G.stats.fired++;
  updateStats();

  // Reset animation state
  G.rktT=0; G.tamT=0; G.rktTrail=[]; G.tamTrail=[]; G.particles=[];
  G.rktActive=true; G.tamActive=false;
  G.explodeActive=false; G.explodeFrame=0;
  G.frame=0; G.phase=1;
  G.stepsData = G.data.steps;
  G.stepsDone = [false,false,false,false,false,false];

  // Calculate intercept point (where Tamir meets rocket)
  // Tamir launched at rktT ≈ 0.50, intercepts at rktT ≈ 0.72
  const ipT = 0.72;
  G.interceptPt = rktPos(ipT);

  // Step activation frames (at 60fps, slowMo is 0.5x)
  const sp = G.slowMo ? 2 : 1;
  G.stepFrames = [30, 60, 90, 120, 150, 200].map(f => f*sp);

  // Show track ID
  document.getElementById('track-display').textContent =
    'TRACK: ' + G.data.track_id;

  resetAlgoPanel();
}

/* ─────────────────────────────────────────────────────────────
   ANIMATION UPDATE
───────────────────────────────────────────────────────────── */
function updateAnim() {
  G.frame++;
  const spd = G.slowMo ? 0.0015 : 0.0030;

  // Step timing
  G.stepsData.forEach((s,i) => {
    if (!G.stepsDone[i] && G.frame >= G.stepFrames[i]) {
      activateStep(i, s);
      if (i === 4) { // step 5: launch Tamir
        G.tamActive = true;
        G.rktAtLaunch = rktPos(G.rktT);
      }
    }
  });

  // Radar ping on detection (step 1 frame)
  if (G.frame === G.stepFrames[0]) G.radarPing = 40;

  // Rocket flight
  if (G.phase === 1 && G.rktActive) {
    G.rktT += spd;
    if (G.rktT >= 1) {
      // Rocket reached target (MISS scenario handled after intercept)
      G.rktActive = false;
      if (!G.explodeActive) showMissOnBuilding();
    }
  }

  // Tamir flight
  if (G.tamActive) {
    G.tamT += spd * 2.8;  // Tamir is faster
    if (G.tamT >= 1 || (G.rktActive && distBetween(tamPos(G.tamT), rktPos(G.rktT)) < 25)) {
      // Intercept!
      G.interceptPt = rktPos(G.rktT);
      G.tamActive = false; G.rktActive = false;
      G.explodeActive = true; G.explodeFrame = 0;
      G.explodeSuccess = G.data.success;
      G.phase = 3;
      completeStep(5, G.data.steps[5]);
      setTimeout(() => showResult(), 2200);
    }
  }
}

function distBetween(a,b) {
  return Math.sqrt((a.x-b.x)**2+(a.y-b.y)**2);
}

function showMissOnBuilding() {
  // Rocket hit a building — explosion at target
  G.interceptPt = {x:L.tgtX, y:L.gnd-40};
  G.explodeActive = true; G.explodeFrame = 0;
  G.explodeSuccess = false; G.phase=3;
  setTimeout(() => showResult(), 2000);
}

/* ─────────────────────────────────────────────────────────────
   ALGORITHM PANEL
───────────────────────────────────────────────────────────── */
function buildAlgoPanel() {
  const container = document.getElementById('algo-steps');
  const labels = ['RADAR DETECTION','TRACK INITIATION','TRAJECTORY PREDICTION',
                  'THREAT ASSESSMENT','INTERCEPT SOLUTION','ENGAGEMENT RESULT'];
  container.innerHTML = '';
  labels.forEach((lbl,i) => {
    const d = document.createElement('div');
    d.className = 'step-card';
    d.id = 'sc-' + i;
    d.innerHTML = `
      <div class="step-hdr" onclick="toggleStep(${i})">
        <span class="step-num">0${i+1}</span>
        <span class="step-dot"></span>
        <span class="step-name">${lbl}</span>
      </div>
      <div class="step-body" id="sb-${i}">
        <div class="step-comp" id="scomp-${i}">—</div>
        <div class="step-fields" id="sfields-${i}"></div>
        <div class="step-formula" id="sform-${i}"></div>
        <div class="step-alert" id="salert-${i}"></div>
        <div class="step-plain" id="splain-${i}"></div>
      </div>`;
    container.appendChild(d);
  });
}

function resetAlgoPanel() {
  for(let i=0;i<6;i++) {
    const c = document.getElementById('sc-'+i);
    if(c) { c.className='step-card'; }
  }
}

function activateStep(i, s) {
  G.stepsDone[i] = true;
  const card = document.getElementById('sc-'+i);
  if (!card) return;
  card.className = 'step-card active';
  document.getElementById('scomp-'+i).textContent = s.component;
  // Fields
  let html = '';
  s.fields.forEach(([k,v]) => {
    html += `<div class="sf-row"><span class="sf-label">${k}</span><span class="sf-val">${v}</span></div>`;
  });
  document.getElementById('sfields-'+i).innerHTML = html;
  document.getElementById('sform-'+i).textContent  = '∫ ' + s.formula;
  document.getElementById('salert-'+i).textContent = s.alert;
  document.getElementById('splain-'+i).textContent = s.plain;
  // Scroll into view
  card.scrollIntoView({behavior:'smooth', block:'nearest'});
  // Update footer info
  document.getElementById('footer-info').textContent =
    `STEP ${i+1}: ${s.step}`;
  // Steps 1-5 complete after 1s
  if (i < 5) setTimeout(() => {
    if(document.getElementById('sc-'+i))
      document.getElementById('sc-'+i).className = 'step-card done';
  }, 1000);
}

function completeStep(i, s) {
  activateStep(i, s);
  const isSuccess = s.success;
  setTimeout(() => {
    const c = document.getElementById('sc-'+i);
    if(c) c.className = 'step-card ' + (isSuccess ? 'done' : 'fail');
  }, 800);
}

function toggleStep(i) {
  const b = document.getElementById('sb-'+i);
  if (b) b.style.display = b.style.display==='block'?'none':'block';
}

/* ─────────────────────────────────────────────────────────────
   RESULT OVERLAY
───────────────────────────────────────────────────────────── */
function showResult() {
  const ok = G.data.success;
  if (ok) G.stats.intercepted++;
  updateStats();
  const overlay = document.getElementById('result-overlay');
  const box     = document.getElementById('result-box');
  box.className = 'result-box' + (ok?'':' fail');
  document.getElementById('res-icon').textContent  = ok ? '✅' : '❌';
  document.getElementById('res-title').textContent = ok ? 'THREAT NEUTRALIZED' : 'INTERCEPTION FAILED';
  document.getElementById('res-title').style.color = ok ? 'var(--green)' : 'var(--red)';
  document.getElementById('res-body').textContent  = G.data.steps[5].plain;
  document.getElementById('res-track').textContent =
    `Track: ${G.data.track_id}  |  Threat: ${G.weapon.name}  |  Level: ${G.data.threat_level}`;
  overlay.classList.add('show');
  document.getElementById('btn-fire').disabled = false;
  document.getElementById('footer-info').textContent =
    ok ? '✅ Threat intercepted! Fire again to run another scenario.'
       : '❌ Miss! Iron Dome is not perfect — ~90% historical success rate.';
}

function closeResult() {
  document.getElementById('result-overlay').classList.remove('show');
}

/* ─────────────────────────────────────────────────────────────
   STATS
───────────────────────────────────────────────────────────── */
function updateStats() {
  document.getElementById('stat-fired').textContent = G.stats.fired;
  document.getElementById('stat-int').textContent   = G.stats.intercepted;
  const r = G.stats.fired > 0
    ? Math.round(G.stats.intercepted/G.stats.fired*100)+'%' : '—';
  document.getElementById('stat-rate').textContent  = r;
}

/* ─────────────────────────────────────────────────────────────
   CONTROLS
───────────────────────────────────────────────────────────── */
function toggleSlow() {
  G.slowMo = !G.slowMo;
  const btn = document.getElementById('btn-slow');
  btn.classList.toggle('active', G.slowMo);
  btn.textContent = G.slowMo ? '▶ NORMAL SPEED' : '🐢 SLOW MOTION';
}

/* ─────────────────────────────────────────────────────────────
   STARFIELD (welcome screen)
───────────────────────────────────────────────────────────── */
function initStarfield() {
  const c = document.getElementById('starfield');
  if (!c) return;
  c.width  = window.innerWidth;
  c.height = window.innerHeight;
  const ctx = c.getContext('2d');
  const stars = Array.from({length:200}, () => ({
    x:Math.random()*c.width, y:Math.random()*c.height,
    r:Math.random()*1.5+.3, a:Math.random(), s:Math.random()*.01
  }));
  function drawStars() {
    ctx.clearRect(0,0,c.width,c.height);
    stars.forEach(s => {
      s.a += s.s;
      if (s.a>1||s.a<0) s.s=-s.s;
      ctx.beginPath(); ctx.arc(s.x,s.y,s.r,0,Math.PI*2);
      ctx.fillStyle=`rgba(200,230,255,${s.a})`; ctx.fill();
    });
    requestAnimationFrame(drawStars);
  }
  drawStars();
}
initStarfield();
</script>
</body>
</html>"""

# ──────────────────────────────────────────────────────────────────
# ENTRY POINT
# ──────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════╗
║           IRON DOME SIMULATION — SERVER STARTED              ║
╠══════════════════════════════════════════════════════════════╣
║  Local:     http://localhost:5000                            ║
║  Network:   http://<YOUR_IP>:5000  (share with your panels)  ║
║                                                              ║
║  Press Ctrl+C to stop the server                             ║
╚══════════════════════════════════════════════════════════════╝
""")
    app.run(host="0.0.0.0", port=5000, debug=False)