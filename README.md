# ESA Astro Pi — ISS Orbital Velocity Estimation

Flight-ready Python submission for the **ESA / Raspberry Pi Astro Pi Mission Space Lab** (deployed aboard the International Space Station), estimating the orbital velocity of the ISS from Earth-observation imagery.

## Repository Structure

```text
.
├── main.py      # Flight submission script (ORB/EXIF/GSD pipeline + commented alternative method)
└── README.md
```

## Methodology

### Primary Method (Active Flight Code)
1. **Image Acquisition:** Captures Earth-facing frames at `4056 × 3040` resolution using `picamzero.Camera` over an ~8-minute (`480 s`) run window.
2. **Timestamp Extraction:** Reads `datetime_original` EXIF metadata from consecutive image pairs to compute $\Delta t$.
3. **Feature Detection & Matching:** Detects up to 1,000 ORB keypoints per frame (`cv2.ORB_create`) and matches descriptors with a Hamming-norm brute-force matcher (`cv2.BFMatcher(..., crossCheck=True)`).
4. **Displacement & Velocity:** Computes mean matched pixel displacement, scales to physical ground distance using the Ground Sampling Distance (`GSD = 12648 cm/px`), and divides by $\Delta t$ to obtain speed in km/s.
5. **Flight Constraint Handling:** Deletes 5 out of 6 intermediate images immediately after processing to stay within Astro Pi image-count/storage limits, writing the running mean to `result.txt` to 3 decimal places.

### Alternative Method (Documented in `main.py` Comments)
A second spherical-geometry approach using `astro_pi_orbit.ISS().coordinates()` is preserved in comments at the bottom of `main.py`. It converts consecutive latitude/longitude coordinates into unit 3D vectors (applying a phase offset for Earth's rotation over $\Delta t$), computes great-circle angular displacement via `arccos` of the dot product, and multiplies by the orbital radius (`6773.34 km`). It was kept commented out due to uncertainty around competition rules regarding `astro_pi_orbit` during submission.

## Runtime Environment
- Designed for **Astro Pi / Raspberry Pi OS** flight hardware with the HQ Camera module.
- Core dependencies: `picamzero`, `exif`, `opencv-python`.
