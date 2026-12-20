# Unexplored Parameter Space: 15 Original MilkDrop Visualization Concepts

**Date:** 2026-12-20  
**Engine target:** `libprojectM 4.1.8` (`milkdrop-vj`, `presets/custom/nx1_*.milk`)  
**Scope:** Original presets engineered around calibrated multi-band audio splitting, 16 / 32 / 64-beat phrase cycles, advanced mathematics, pure `#000000` voids, and restrained dark-club lighting.

---

## 0. Shared Visual & Technical Grammar

Every concept below obeys five canonical design principles established from live testing in `milkdrop-vj`:

1. **Calibrated 4-Band Acoustic Splitting (`48 kHz`):** Never rely on `bass_att` (`0–4 kHz`) alone. Reuse our verified Stage 2 dual-sensor bridge (`wavecode_2` time-domain `bSpectrum=0` silence gate at `-77.2 dBFS` flat + `wavecode_3` measured-tilt `bSpectrum=1` FFT) to drive separate geometry, physics, and color channels from **Low** (`50–400 Hz`), **Low-Mid** (`400–1,150 Hz`), **High-Mid** (`1,150–4,000 Hz`), and **Treble** (`4,000–16,000 Hz`).
2. **16 / 32 / 64-Beat Phrase Cycles:** Structure macro-morphs (camera plane, topological index, symmetry group, attractor regime) on repeating 16-, 32-, and 64-beat cycles rather than aimless drift.
   - *Engine note:* `libprojectM 4.1.8` does not yet receive `milkdrop-vj`'s Tap Tempo BPM inside `.milk` scripts. Until a future `milkdrop-vj` bridge exposes Tap BPM (if desired), presets can run an in-preset 64-bit `gmegabuf` Low-band onset-interval beat tracker (locking to `115–150 BPM` within 8 beats) with a smooth wall-clock fallback (`128 BPM`).
3. **Pure `#000000` Void First:** Presets live cleanly inside a true black void so they work both solo and layered in **Additive** mode over a second deck.
4. **Dark Atmospheric Washes (Epilepsy-Safe Restraint):** Short, rapid whole-screen washes (`40–110 ms` exponential decay) are used as rhythmic punctuation strictly in **dark, low-luminance hues** — deep forest green `(0.02, 0.11, 0.05)`, midnight blue `(0.02, 0.05, 0.14)`, dark oxblood red `(0.13, 0.02, 0.03)`, and graphite grey `(0.07, 0.08, 0.09)` — capped below `0.14` Rec.709 luminance.
5. **Hard Exclusions:** Zero full-screen white, pink, or bright high-luminance flashes; zero rainbow hue-cycles; zero zoom-tunnel clichés.

> [!NOTE]
> **Engine readiness reminder:** Any concept below that combines custom `wave` geometry with `comp` shaders waits on the three open Trap #13 checks (`PSVERSION_COMP=0`, `warp` feedback mapping, and `4:3` / `1:1` aspect). Pure-`comp` analytical concepts can be prototyped immediately without waiting on `warp` mapping.

---

## Domain I — Space & Astrophysics

### 1. Pulsar Magnetosphere & Light-Cylinder Caustics (`nx1_pulsar_magnetosphere`)
- **The Idea:** An oblique rotating neutron star whose dipole magnetic field lines $r = R_{\max}\sin^2\theta$ are rigidly co-rotating with the star until they hit the **light cylinder** ($R_{\text{LC}} = c/\Omega$), where field lines can no longer close and snap open into polar current sheets. You see razor-fine cobalt and slate magnetic arches rotating in pitch black, with faint twin curvature-radiation caustics sweeping like a dark lighthouse whenever the magnetic axis crosses the line of sight.
- **Audio & Frequency Split:**
  - **Low:** Drives magnetic-axis nutation wobble and brief midnight-blue / dark-oxblood magnetospheric washes when the open polar cap sweeps past the viewer.
  - **Mid:** Controls the plasma charge density along open polar field lines (thin cyan-slate streaming arcs).
  - **High:** Triggers fine synchrotron glints along the light-cylinder shear boundary.
- **16 / 32 / 64-Beat Cycle:** Over 64 beats, the magnetic inclination angle $\alpha$ glides smoothly from a nearly aligned rotator ($12^\circ$, calm concentric arches) through an orthogonal pulsar ($84^\circ$, sharp double-pulse caustics on beats 1 and 9 of each 16-beat bar) and back.
- **Engine Implementation:** `gmegabuf` integrates 32 dipole field lines in 3D (`wavecode_0/1` dotted/line curves with depth shading); `comp` renders the dark light-cylinder boundary glow and relativistic beaming caustics. Zero 8-bit `warp` precision risk.

### 2. Restricted Three-Body Trojan Halo Orbits (`nx1_lagrange_trojans`)
- **The Idea:** The circular restricted three-body problem (CR3BP) in a co-rotating frame. Ultra-fine dark-slate and Prussian-blue zero-velocity **Hill equipotential contours** trace the five Lagrange saddles ($L_1$–$L_5$) in `comp`, while 1,024 massless particles (`gmegabuf` symplectic Leapfrog integrator) execute authentic **tadpole** and **horseshoe** orbits librating around $L_4$ and $L_5$.
- **Audio & Frequency Split:**
  - **Low:** Modulates the effective mass ratio $\mu$ slightly, causing the $L_1$/$L_2$ potential necks to breathe open and closed on kicks, accompanied by a dark graphite-grey field wash on bar downbeats.
  - **Mid:** Injects gentle out-of-plane energy so particles lift into 3D **Lissajous halo orbits** around $L_4$ and $L_5$.
  - **High:** Highlights velocity shear — particles passing close to the $L_3$ turning point glint briefly in pale steel-amber.
- **16 / 32 / 64-Beat Cycle:** Every 32 beats, a slow tidal perturbation transfers a sub-population from tight $L_4$/$L_5$ tadpoles across $L_3$ into full horseshoe orbits, then re-captures them over beats 33–64.
- **Engine Implementation:** 64-bit EEL2 symplectic integration in `gmegabuf` (exact energy conservation, no numerical drift) rendered via `wavecode_0/1`; `comp` evaluates the analytical Jacobi potential $U(x,y)$ per pixel for crisp sub-pixel contour lines over pure `#000000`.

### 3. Schwarzschild Photon Ring & Shapiro Echoes (`nx1_photon_ring`)
- **The Idea:** A minimalist, astrophysically faithful black hole rendered purely as light bending around a pitch-black shadow of critical impact parameter $b_c = 3\sqrt{3}M$. Rather than a loud sci-fi fireball, the scene shows a stark `#000000` event horizon framed by a thin, razor-sharp $n=1$ **photon ring** and a dim, asymmetrically Doppler-beamed accretion disk: cold deep-slate blue on the approaching limb, dark smoldering crimson on the receding limb.
- **Audio & Frequency Split:**
  - **Low:** Sends a slow gravitational-lensing shimmer through the $n=1$ photon ring and pulses the receding limb with a deep oxblood atmospheric wash.
  - **Mid:** Drives differential Keplerian shear streaks ($\Omega \propto r^{-3/2}$) across the thin accretion sheet using `sampler_noisevol_hq`.
  - **High:** Sparks discrete orbiting hot-spot **Shapiro echoes** — a single dim flare whose secondary lensed image appears on the opposite side of the shadow half a beat later.
- **16 / 32 / 64-Beat Cycle:** Over 64 beats, observer inclination tilts smoothly from near face-on ($8^\circ$, pure concentric Einstein rings) to near edge-on ($85^\circ$, dramatic top/bottom lensed arcs) and returns.
- **Engine Implementation:** Pure analytical `comp` shader (exact deflection approximation $\Delta\phi(b)$ + `sampler_noisevol_hq` spiral lookup). Zero `warp` dependency, very fast GPU time (`~0.8–1.2 ms` estimated), spotless black void outside the disk.

---

## Domain II — Higher-Dimensional Mathematics & Topology

### 4. 4D Clifford Torus & Isoclinic Hopf Unfolding (`nx1_clifford_hopf_4d`)
- **The Idea:** Points on the flat **Clifford torus** $T^2 = \{(z_1, z_2) \in \mathbb{C}^2 : |z_1| = |z_2| = 1/\sqrt{2}\}$ inside the 3-sphere $S^3 \subset \mathbb{R}^4$, undergoing true 4D **isoclinic double rotations** simultaneously in the orthogonal $(x,w)$ and $(y,z)$ planes — a motion impossible in 3D. Under stereographic projection to $\mathbb{R}^3$, linked Villarceau circles turn inside-out through the projection pole without ever self-intersecting.
- **Audio & Frequency Split:**
  - **Low:** Drives the 4th-dimensional $(x,w)$ rotation speed (causing the torus to invert smoothly through the center on heavy drops) and triggers a brief deep-indigo whole-screen depth wash on beat 1 of 16.
  - **Mid:** Modulates the torus aspect angle $\eta \in (0, \pi/2)$ ($|z_1|=\cos\eta, |z_2|=\sin\eta$), shifting dominance between the inner core ring and outer enveloping fibers.
  - **High:** Illuminates tangent crossing glints where projected Hopf fibers overlap in 2D screen space.
- **16 / 32 / 64-Beat Cycle:** Every 16 beats, the rational torus-knot winding ratio $(p, q)$ steps cleanly along a harmonic ladder: $(2,3) \to (3,5) \to (5,8) \to (1,1)$ Villarceau fibers, completing a full topological cycle every 64 beats.
- **Engine Implementation:** 64-bit quaternion/4D rotation in `per_frame` + `wavecode_0/1` parametric fibers (`1,024` points total), with clean fast-decay `warp` trails and finite-radius `comp` black-floor gating.

### 5. Hyperbolic Poincaré Disk Tessellation & Horocyclic Flow (`nx1_poincare_tiling`)
- **The Idea:** An exact non-Euclidean tiling of the hyperbolic plane $\mathbb{H}^2$ mapped into the open Poincaré unit disk $|z| < 1$ inside a pure black margin. Every tile is congruent in hyperbolic space yet shrinks infinitely toward the circular horizon. Using iterative **Möbius circle inversions** inside `comp`, the lattice stays razor-sharp at every zoom level with zero texture blur.
- **Audio & Frequency Split:**
  - **Low:** Drives smooth hyperbolic translation along a geodesic (isometric gliding through the infinite lattice) plus restrained deep forest-green or dark slate washes on beat-1 of 16-beat bars.
  - **Mid:** Modulates geodesic edge thickness and subtle alternating dual-graph shading (deep emerald vs. charcoal).
  - **High:** Sends concentric phase ripples along **horocycles** tangent to the ideal boundary $|z| = 1$.
- **16 / 32 / 64-Beat Cycle:** Every 32 beats, the Coxeter reflection angles morph smoothly between dual hyperbolic symmetry groups (e.g., $\{7,3\}$ heptagonal lattice $\leftrightarrow$ $\{5,4\}$ right-angled pentagons $\leftrightarrow$ $\{8,3\}$ octagonal web).
- **Engine Implementation:** Pure analytical `comp` shader (16–24 iterations of fundamental-domain circle folding per pixel — fast, exact, zero 8-bit `warp` artifacts, exact `#000000` outside $|z| = 0.86$).

### 6. Calabi-Yau Quintic Cross-Section (`nx1_calabi_yau_slice`)
- **The Idea:** A real 3D projection of the complex algebraic surface $z_1^n + z_2^n = 1$ in $\mathbb{C}^2$ (the canonical building block of string-theory Calabi-Yau manifolds). Rendered not as a solid plastic mesh, but as translucent smoked-glass and dark-teal/ochre **interference ribs** over pitch black, revealing nested $n$-fold folded sheets that appear to interpenetrate cleanly because they are separated in the hidden 4th dimension $\text{Im}(z_2)$.
- **Audio & Frequency Split:**
  - **Low:** Rotates the hidden complex phase projection angle $\alpha \in [0, 2\pi]$ (`w = cos(α)·Im(z1) + sin(α)·Im(z2)`), unfolding hidden lobes smoothly with low-end swells.
  - **Mid:** Modulates the rib-spacing frequency and surface curvature translucency.
  - **High:** Traces fine golden-slate geodesic contours along the singular branch cuts.
- **16 / 32 / 64-Beat Cycle:** Steps the manifold degree $n = 3 \to 4 \to 5 \to 6$ across 64 beats (16 beats per symmetry family) via smooth amplitude crossfades so sheets materialize out of pure black without hard cuts.
- **Engine Implementation:** Parametric `(u, v)` complex-branch patches evaluated across `wavecode_0/1` (`1,024` points) or analytical 2D complex-slice distance field in `comp` (zero feedback needed).

---

## Domain III — Physics & Wave Mechanics

### 7. Chladni Nodal Topography & Migrating Sand Grains (`nx1_chladni_nodal`)
- **The Idea:** A dark vibrating plate showing exact analytical 2D Helmholtz eigenmodes:
  $$u(x, y) = a\,\cos(m\pi x)\cos(n\pi y) + b\,\cos(n\pi x)\cos(m\pi y)$$
  Instead of glowing antinodes, the **nodal valleys** ($|u| \approx 0$) appear as razor-fine dark-silver and deep-teal topographic contour lines, while 1,024 simulated sand grains in `gmegabuf` physically scatter away from vibrating antinodes (velocity proportional to $|u|$) and settle along the moving nodal ridges.
- **Audio & Frequency Split:**
  - **Low:** Controls the fundamental mode mixing ratio $a/b$ and drives a subtle dark-red phase tint inside the negative-phase antinode pockets on kicks.
  - **Mid:** Adds a secondary higher-order harmonic mode $(m_2, n_2)$ that gently bends and splits the nodal web.
  - **High:** Controls grain agitation energy — high-frequency percussion literally shakes grains off the nodal lines into brief shimmering clouds before they re-settle.
- **16 / 32 / 64-Beat Cycle:** Curated harmonic eigenmode progression every 16 beats: `(2,3) -> (3,5) -> (4,7) -> (5,8)`, returning cleanly every 64 beats.
- **Engine Implementation:** Analytical nodal topography in `comp` (zero 8-bit PDE risk, finite soft circular boundary to `#000000`) + 64-bit `gmegabuf` gradient-descent particle physics in `wavecode_0/1`.

### 8. Kuramoto-Sakaguchi Chimera Ring (`nx1_kuramoto_chimera`)
- **The Idea:** 256–512 coupled nonlinear phase oscillators arranged in a dark 3D ring/ribbon in `gmegabuf` obeying the non-local Kuramoto-Sakaguchi equation:
  $$\dot{\theta}_i = \omega_i - \frac{K}{N}\sum_{j} G(i-j)\sin(\theta_i - \theta_j + \alpha)$$
  With a phase lag $\alpha \approx 1.45$, identical oscillators spontaneously break symmetry into a **chimera state**: half the ring freezes into an eerie, perfectly synchronized dark-teal wave while the opposite arc boils in incoherent dark-crimson turbulence.
- **Audio & Frequency Split:**
  - **Low:** Modulates coupling strength $K$ across the critical synchronization threshold $K_c$ — heavy drops pull chaotic arcs into sudden locked symmetry, accompanied by a dark forest-green or midnight-blue whole-screen wash.
  - **Mid:** Nudges the phase lag $\alpha$, causing the coherent island to drift around the ring like a dark eye.
  - **High:** Renders phase-slip arcs (brief thin sparks) strictly where $|\theta_{i+1} - \theta_i|$ crosses $\pi$.
- **16 / 32 / 64-Beat Cycle:** Over 64 beats, the coupling kernel width shifts through three regimes: full global lock (beats 1–16) $\to$ drifting chimera split (beats 17–48) $\to$ two-cluster antiphase breathing (beats 49–64).
- **Engine Implementation:** Exact 64-bit float ODE integration in `per_frame` via `gmegabuf` (`O(N)` via fast cosine-kernel order parameters $R\cos\Psi, R\sin\Psi$ — runs in `< 0.2 ms` CPU!), rendered as clean 3D ribbon + phase arcs in `wavecode_0/1` and `comp`.

### 9. Faraday Pilot-Wave Walking Droplets (`nx1_faraday_pilot_wave`)
- **The Idea:** Inspired by Yves Couder's hydrodynamic quantum analogs: 8–12 dark-fluid droplets bouncing on a vertically vibrated bath. Each bounce emits a decaying circular **Bessel standing wave** $J_0(k r) e^{-t/\tau}$ in `comp`, and each droplet is propelled horizontally by the exact local gradient $-\nabla h(x,y)$ of the combined wavefield stored in `gmegabuf`. Without any fake attractors, droplets spontaneously form quantized orbiting pairs, promenading triads, and quantum-corral interference standing lattices.
- **Audio & Frequency Split:**
  - **Low:** Drives the Faraday subharmonic bath forcing (modulating wave memory $\tau$ and pulsing a subtle dark petrol-blue / graphite interference wash on beat-1).
  - **Mid:** Tunes the bath wavenumber $k$ (shifting the quantized orbital radii of droplet pairs).
  - **High:** Flashes pinpoint specular bounce rings at the exact `(x, y)` coordinates of each droplet.
- **16 / 32 / 64-Beat Cycle:** Over 32 beats, bath memory $\tau$ ramps slowly upward (from short-memory crisp single orbits at beat 1 toward deep long-memory chaotic interference near the Faraday threshold at beat 28), then damps cleanly back to crisp order on beat 1 of the next 32-beat phrase.
- **Engine Implementation:** Analytical superposition of 8–12 damped Bessel sources in `comp` (100% immune to 8-bit `warp` rounding!) coupled with 64-bit `gmegabuf` droplet dynamics in `per_frame`.

---

## Domain IV — Neurochemistry & Electrophysiology

### 10. Cortical Action-Potential Lattice (FitzHugh-Nagumo Network) (`nx1_cortical_waves`)
- **The Idea:** A dark, minimal 3D cortical sheet of `16×16 = 256` excitable neurons simulated in `gmegabuf` with exact 64-bit **FitzHugh-Nagumo** dynamics ($\dot{v} = v - v^3/3 - w + I$, $\dot{w} = \varepsilon(v + a - b w)$). At rest, the sheet is almost invisible obsidian charcoal. When acoustic energy crosses firing threshold, luminous deep-cyan and muted-amber **action-potential wavefronts** propagate across the curved cortical mesh, leaving a dark indigo **refractory shadow** behind them that prevents backward firing and naturally forms hypnotic spiral waves.
- **Audio & Frequency Split:**
  - **Low:** Delivers rhythmic thalamic input volleys $I_{\text{low}}$ to deep cortical nodes, launching clean planar or radial depolarization waves and a brief dark-indigo wash.
  - **Mid:** Modulates lateral synaptic conductivity and recovery timescale $\varepsilon$, steering waves from planar sweeps into self-sustaining re-entrant spirals.
  - **High:** Fires brief fine dendritic calcium pinpoints across already-depolarized crest nodes.
- **16 / 32 / 64-Beat Cycle:** Mirrors macroscopic brain-state shifts across 64 beats: slow-wave delta sweeps (beats 1–16) $\to$ traveling alpha rings (beats 17–32) $\to$ colliding double spirals (beats 33–48) $\to$ refractory reset and quiet emergence (beats 49–64).
- **Engine Implementation:** All 256 ODE nodes run in exact 64-bit `gmegabuf` inside `per_frame` (completely immune to the 8-bit `warp` PDE freeze!), rendered as a clean 3D synaptic mesh via `wavecode_0/1` plus smooth spatial interpolation in `comp`.

### 11. Synaptic Cleft Vesicle Release & Receptor Kinetics (`nx1_synaptic_cleft`)
- **The Idea:** An abstract, dark-field nanoscale cross-section of a 20 nm **synaptic cleft**. Two dark curved membrane horizons face each other across pitch black. Presynaptic active zones release discrete clouds of neurotransmitter molecules (`gmegabuf` Brownian drift + electric-field guidance) that cross the black gap and stochastically bind to postsynaptic ion-channel rings, opening narrow shafts of deep emerald or dark crimson ionic current before unbinding and clearing via reuptake.
- **Audio & Frequency Split:**
  - **Low:** Triggers synchronized **vesicle exocytosis** bursts from presynaptic release zones, paired with a subtle dark-oxblood or dark-green postsynaptic potential wash across the lower membrane.
  - **Mid:** Governs receptor open-state dwell time and current-filament length across the postsynaptic membrane.
  - **High:** Controls Brownian thermal jitter and fast reuptake-transporter sparks returning particles across the cleft.
- **16 / 32 / 64-Beat Cycle:** Models **short-term synaptic plasticity** over 32 beats: paired-pulse facilitation builds release probability over beats 1–24, followed by vesicle-pool depletion and quiet recovery over beats 25–32.
- **Engine Implementation:** 64-bit `gmegabuf` particle diffusion & Markov 2-state receptor binding (`bound/unbound`) rendered with `wavecode_0/1` over analytical membrane field shaders in `comp`.

### 12. Retinotopic Klüver Form Constants (`nx1_kluver_v1_cortex`)
- **The Idea:** Derived directly from Bressloff & Cowan's mathematical model of **primary visual cortex (V1)** lateral-inhibition symmetry breaking. A calm, low-contrast Turing stripe/hexagonal standing wave on the flat cortical sheet $(u, v)$ is mapped back to retinal polar coordinates via the **complex logarithm** $w = \ln(z)$ ($u = \ln r$, $v = \theta$). That single conformal map naturally generates the four classical Klüver perceptual form constants — **cobwebs, lattices, funnels, and logarithmic spirals** — rendered in dark obsidian, muted slate-blue, deep moss-green, and dark crimson (strictly low-luminance and smooth, with zero harsh strobe flicker).
- **Audio & Frequency Split:**
  - **Low:** Modulates cortical disinhibition gain (smoothly raising pattern contrast out of pitch black on low-end swells) and slow inward/outward log-radial drift.
  - **Mid:** Rotates V1 orientation-column angle $\phi$, morphing concentric cobwebs continuously into logarithmic spirals and radial funnels.
  - **High:** Adds subtle high-spatial-frequency hypercolumn interference ripples along the contour edges.
- **16 / 32 / 64-Beat Cycle:** Completes one smooth tour of all four Klüver symmetry eigenmodes over 64 beats (16 beats per form constant: tunnel/funnel $\to$ spiral $\to$ cobweb $\to$ hexagonal lattice).
- **Engine Implementation:** Pure analytical `comp` shader (sum of 3–6 cortical plane waves evaluated in log-polar coordinates `(log(r), theta)` with a $C^2$ outer radial fade to `#000000`). Ultra-fast GPU time (`< 0.5 ms` estimated), zero 8-bit feedback issues.

---

## Domain V — Psychology, Perception & Cognitive Geometry

### 13. Multistable Necker / Isometric Ambiguity Engine (`nx1_bistable_geometry`)
- **The Idea:** An exploration of **bistable visual perception**. Minimal, razor-sharp nested wireframes (Necker hypercubes, isometric Schröder staircases, and dual Mach-folded planes) float in pure `#000000` void with **strictly orthographic projection** (zero perspective foreshortening and zero depth-fog cues). Because both 3D interpretations are mathematically identical, the viewer's own visual cortex spontaneously flips the object's depth inside-out while watching.
- **Audio & Frequency Split:**
  - **Low:** Introduces subtle, brief dark-slate or deep-teal **ambiguity nudges** (dim shading of one candidate face for 150 ms) on beat-1 of 16-beat bars to gently flip the observer's perceived 3D orientation without breaking the dark void.
  - **Mid:** Applies slow, continuous orthographic rotation through the exact "accidental" alignment angles where faces collapse to single lines and re-open inverted.
  - **High:** Draws fine, quiet vertex ticks and edge-intersection phase glints.
- **16 / 32 / 64-Beat Cycle:** Alternates smoothly across 64 beats between three classical multistable topologies: nested Necker 4-cube (beats 1–24) $\to$ rotating isometric Penrose/Schröder fold (beats 25–48) $\to$ dual counter-rotating Mach silhouette (beats 49–64).
- **Engine Implementation:** Exact 3D/4D orthographic vertex projection in `gmegabuf` + `wavecode_0/1` crisp line edges, plus subtle face-occlusion cues in `comp`.

### 14. Coherent-Motion Attentional Horizon (`nx1_point_light_coherence`)
- **The Idea:** Inspired by Gunnar Johansson's **biological motion** experiments and random-dot kinematograms in visual psychophysics. 512 dim points drift in pitch black. When coherence is low, the screen looks like silent, uncorrelated deep-space dust. As coherence rises, subsets of points smoothly **phase-lock** onto hidden coupled kinematic skeletons (a double spherical pendulum, a murmuration ridge, counter-rotating gimbal rings) — your brain suddenly perceives a living, solid 3D structure made of almost nothing, then watches it dissolve back into dark entropy after the drop.
- **Audio & Frequency Split:**
  - **Low:** Controls the **perceptual coherence ratio** $c \in [0, 1]$ (fraction of points locked to the hidden kinematic manifold vs. Brownian drift) and triggers a brief dark forest-green or dark-slate breathing wash right as lock crosses `80%`.
  - **Mid:** Drives the kinematic manifold's angular momentum and wave propagation along the hidden skeleton.
  - **High:** Modulates subtle point-size crispness and micro-parallax glints along the active vertices.
- **16 / 32 / 64-Beat Cycle:** Builds tension over 16 beats (gradual rise in coherence from `15%` to `100%` locked form at the drop), holds and morphs the locked structure over beats 17–32, then fractures and re-locks onto a new kinematic archetype over beats 33–64.
- **Engine Implementation:** 64-bit `gmegabuf` particle + kinematic state engine in `per_frame`, drawn with dual `wavecode_0/1` dot layers (`1,024` points) over clean fast-decay `warp` trails.

### 15. Predictive-Coding Surprise Field (`nx1_predictive_error`)
- **The Idea:** Directly applies **predictive processing** (Friston's free-energy principle) to live club music — extending our Stage 2 sliding-window math into a generative cognitive instrument. `gmegabuf` continuously learns a beat-synchronous **expectation template** of the last 16 beats' 4-band acoustic profile and computes the real-time **prediction error**:
  $$\varepsilon_b(t) = E_b(t) - \hat{E}_b(t \bmod 16\text{ beats})$$
  When a track stays in a steady groove ($|\varepsilon| \approx 0$), the visualization settles into a calm, deeply symmetric obsidian-and-midnight-blue geometric mandala. The instant a drum fill, breakdown, filter sweep, or drop breaks the musical expectation, the exact frequency-band mismatch fractures outward as dark-crimson and muted-amber shear waves proportional to surprise $|\varepsilon|$, then smoothly heals back into symmetry as the internal model adapts.
- **Audio & Frequency Split:**
  - **Low Error ($\varepsilon_{\text{Low}}$):** Fractures the inner radial symmetry core and triggers a brief dark-oxblood atmospheric wash on unexpected drops or dropped kicks.
  - **Mid Error ($\varepsilon_{\text{Mid}}$):** Twists the harmonic interference lattice asymmetrically whenever new synth/vocal phrasing enters.
  - **High Error ($\varepsilon_{\text{High}}$):** Scatters fine crystalline residual filaments along the outer perimeter on unexpected cymbal crashes or hi-hat pattern changes.
- **16 / 32 / 64-Beat Cycle:** Uses a 16-beat circular expectation memory (updated via exponential moving average at rate $\alpha_{\text{learn}}$) paired with a 64-beat macro-symmetry shift so even a steady groove breathes slowly while staying ultra-sensitive to real musical surprises.
- **Engine Implementation:** Stage 2's calibrated 4-band FFT bridge (`wavecode_2/3`) + 16-beat expectation ring in `gmegabuf`, driving an analytical radial interference & fracture shader in `comp` (zero `warp` precision risk, ultra-fast GPU time).

---

## Domain VI — 3D Volumetric Fractals & Negative-Space Architecture *(Curated User Additions)*

Four novel, visually distinct 3D raymarched fractal concepts selected from the user's 10-idea shortlist (prioritizing volumetric transparency, figure-ground inversion, musical parameter bifurcations, and organic morphology; skipping orthographic projection illusions and zoom-corridor motifs based on Domain V live feedback).

### 16. Glass-Volumetric Mandelbox Internal Anatomy (`nx1_glass_mandelbox`)
- **The Idea:** Instead of rendering a Mandelbox as an opaque clay solid that hides its interior, treat the fractal as a **translucent, refractive glass volume**. Rays march *through* the fractal medium using Beer-Lambert light absorption and accumulated internal fold scattering, revealing glowing nested chambers and hidden geometric anatomy normally occluded by opaque surfaces.
- **Audio & Frequency Split:**
  - **Low:** Modulates effective refractive bend and glass breathing scale on bass kicks.
  - **Mid:** Shifts internal light-absorption color chemistry (abyssal teal $\leftrightarrow$ deep amethyst / charcoal).
  - **High:** Sparks crisp internal specular glints along sharp nested fold planes.
- **16 / 32 / 64-Beat Cycle:** 64-beat anatomical depth-slice tour (16 beats per internal clipping/refraction layer, smoothly gliding from outer shell into deep core chambers and back).
- **Engine Implementation:** Pure `comp` volumetric raymarching (fixed step budget tuned for `< 1.8 ms` GPU, zero 8-bit `warp` precision dependency).

### 17. Apollonian Foam Cathedral Negative Space (`nx1_apollonian_cathedral`)
- **The Idea:** Classic **figure-ground inversion** of an infinite 3D Apollonian sphere packing. Instead of rendering solid spheres, the raymarcher carves out the spheres and illuminates the soaring, gothic **cathedral vaults formed by the negative-space voids** between them — dark obsidian void framed by deep amethyst, smoked antique gold, and glacier-cyan tangency seams.
- **Audio & Frequency Split:**
  - **Low:** Modulates sphere-inversion fold density so the vaulted negative-space chambers breathe open and closed on kicks.
  - **Mid:** Sweeps negative-space illumination temperature between moody antique gold and deep nocturnal purple.
  - **High:** Fires pinpoint specular glints strictly at the tangent contact points where spheres kiss.
- **16 / 32 / 64-Beat Cycle:** 64-beat architectural tour smoothly switching between three Apollonian inversion variants every 16–32 beats.
- **Engine Implementation:** Pure `comp` analytical Apollonian SDF raymarching (`~0.8–1.2 ms` estimated GPU, zero `warp` risk).

### 18. Mandelbox Fold-Constant Phase Transition (`nx1_mandelbox_bifurcation`)
- **The Idea:** Uses the Mandelbox mathematical fold parameters (`scale` and `minRadius`) directly as **musical phase-transition controls**. Smoothly interpolating across bifurcation thresholds transforms a single 3D world in front of the viewer through four distinct states of matter — **solid architectural monolith $\to$ porous coral lattice $\to$ delicate filamentous web $\to$ skeletal void** — without ever hard-cutting.
- **Audio & Frequency Split:**
  - **Low:** Drives fold-constant interpolation; heavy drops push across critical bifurcation edges with restrained dark atmospheric washes.
  - **Mid:** Controls structural folding velocity and internal ambient-occlusion tinting.
  - **High:** Ignites fine crystalline structure bursts right at the porous-to-filamentous critical points.
- **16 / 32 / 64-Beat Cycle:** 64 beats step smoothly across 4 curated fold-constant worlds (16 beats per phase state), or 128-beat full macro-arc.
- **Engine Implementation:** Pure `comp` animated-parameter Mandelbox SDF raymarcher (`~1.1–1.5 ms` estimated GPU).

### 19. Mandelbulb Power-8 Deep-Sea Organism (`nx1_mandelbulb_organism`)
- **The Idea:** Reimagines the Power-8 Mandelbulb not as a cold math sculpture, but as a **living, breathing bioluminescent abyssal creature**. Uses smooth organic lobe respiration, subsurface-scattering-style vein illumination (dark oxblood / wine-magenta body vs. midnight-indigo and bioluminescent cyan-viridian pulsing veins), and delicate micro-ripples across its lobes.
- **Audio & Frequency Split:**
  - **Low:** Drives slow organic respiration (subtle `0.85 -> 1.15` lobe expansion & contraction synchronized to bass weight).
  - **Mid:** Controls subsurface bioluminescent vein glow threading through the fractal crevices.
  - **High:** Sends fine shimmering acoustic ripples across the outer lobe surfaces.
- **16 / 32 / 64-Beat Cycle:** 64-beat respiration, power-morph (`p = 6 -> 8 -> 10 -> 8`), and slow orbital inspection cycle.
- **Engine Implementation:** Pure `comp` Power-8 Mandelbulb SDF raymarcher with orbit-trap subsurface vein coloring (`~1.2–1.6 ms` estimated GPU).

---

## Summary & Feasibility Matrix (Pick Your First 2–3 to Prototype)

| # | Concept | Domain | Core Engine Path | 8-Bit Risk | Needs Trap #13 Checks First? | Est. GPU Cost* |
| :-: | :--- | :--- | :--- | :---: | :---: | :---: |
| **1** | Pulsar Magnetosphere | Space | `gmegabuf` + `wave` + `comp` | None | Yes (wave+comp) | Low (`~0.8 ms`) |
| **2** | Lagrange Trojan Halo Orbits | Space | `gmegabuf` + `wave` + `comp` | None | Yes (wave+comp) | Low (`~0.9 ms`) |
| **3** | Schwarzschild Photon Ring | Space | Pure analytical `comp` + 3D noise | None | **No** (pure `comp`) | Low (`~0.9 ms`) |
| **4** | 4D Clifford & Hopf Unfolding | Math | `gmegabuf` + `wave` + `comp` | None | Yes (wave+comp) | Low (`~0.7 ms`) |
| **5** | Hyperbolic Poincaré Disk | Math | Pure analytical `comp` | None | **No** (pure `comp`) | Low (`~0.7 ms`) |
| **6** | Calabi-Yau Quintic Slice | Math | `wave` or pure `comp` | None | Optional (`comp`-only ready) | Low–Med (`~1.0 ms`) |
| **7** | Chladni Nodal & Sand Grains | Physics | `gmegabuf` + `wave` + `comp` | None | Yes (wave+comp) | Low (`~0.9 ms`) |
| **8** | Kuramoto Chimera Ring | Physics | `gmegabuf` + `wave` + `comp` | None | Yes (wave+comp) | Low (`~0.8 ms`) |
| **9** | Faraday Walking Droplets | Physics | `gmegabuf` + analytical `comp` | None | **No** (pure `comp`) | Low (`~0.8 ms`) |
| **10** | Cortical FitzHugh-Nagumo Lattice | Neuro | `gmegabuf` + `wave` + `comp` | None | Yes (wave+comp) | Low (`~0.9 ms`) |
| **11** | Synaptic Cleft Vesicle Kinetics | Neuro | `gmegabuf` + `wave` + `comp` | None | Yes (wave+comp) | Low (`~0.9 ms`) |
| **12** | Retinotopic Klüver V1 Cortex | Neuro | Pure analytical `comp` | None | **No** (pure `comp`) | Very Low (`~0.5 ms`) |
| **13** | Multistable Necker Ambiguity | Psych | `gmegabuf` + `wave` + `comp` | None | Yes (wave+comp) | Very Low (`~0.6 ms`) |
| **14** | Coherent-Motion Point-Light | Psych | `gmegabuf` + `wave` | None | Yes (wave+comp) | Very Low (`~0.6 ms`) |
| **15** | Predictive-Coding Error Field | Psych | Stage 2 FFT + `gmegabuf` + `comp` | None | **No** (pure `comp`) | Very Low (`~0.6 ms`) |
| **16** | Glass-Volumetric Mandelbox | 3D Fractals | Pure `comp` volumetric raymarching | None | **No** (pure `comp`) | Medium (`~1.5 ms`) |
| **17** | Apollonian Foam Cathedral | 3D Fractals | Pure `comp` negative-space SDF | None | **No** (pure `comp`) | Low (`~0.9 ms`) |
| **18** | Mandelbox Fold Phase Transition | 3D Fractals | Pure `comp` animated-fold SDF | None | **No** (pure `comp`) | Medium (`~1.3 ms`) |
| **19** | Mandelbulb Deep-Sea Organism | 3D Fractals | Pure `comp` Power-8 SDF + orbit trap | None | **No** (pure `comp`) | Medium (`~1.3 ms`) |

*\*Estimated GPU times are unmeasured hypotheses until timed via `GL_TIME_ELAPSED` with VSync OFF (provisional, laptop-limited).*

### Suggested First Trio to Build (High Impact, Zero 8-Bit Risk)
If you want three radically different presets that showcase the full range of our new engine:
1. **Pure-`comp` immediate build (zero Trap #13 blocker):** **#5 Hyperbolic Poincaré Disk** or **#15 Predictive-Coding Surprise Field** or **#3 Schwarzschild Photon Ring**.
2. **Physics/Neuro `gmegabuf` simulation (after quick Trap #13 checks):** **#9 Faraday Walking Droplets** (pure `comp` wavefield!) or **#10 Cortical Action-Potential Lattice** or **#8 Kuramoto Chimera Ring**.
3. **4D Geometry / Perception:** **#4 4D Clifford Torus & Hopf Unfolding** or **#14 Coherent-Motion Point-Light Horizon**.
