# Task: Build a Single-File WebUI for PSFCraft

You are implementing a **web-based visualization interface** for **PSFCraft**, a Python module used to simulate and analyze Point Spread Functions (PSFs).

The goal is to produce a **single static HTML file** that can run entirely **client-side** (no backend) and will be deployed on **GitLab Pages**.

The UI is meant for **presentations, teaching, and outreach**, so responsiveness and visual clarity are more important than full scientific fidelity.

---

# Project Context

PSFCraft is located in:

```
./psfcraft
```

The PSF computation relies primarily on **poppy**, which is cloned in:

```
./poppy
```

Example usage is available in:

```
notebooks/Introduction_PSFCraft.ipynb
```

Your first step should be to inspect the notebook to understand:

* how PSF objects are created
* what parameters control the optical system
* how aberrations are defined
* how detector sampling works
* how the PSF image is produced

---

# High-Level Goal

Create a **client-side interactive viewer** allowing users to explore how optical parameters affect the PSF.

The application must:

* visualize PSFs
* allow interactive parameter control
* support multiple visualization modes

---

# Hard Constraints

1. The final output must be **ONE SINGLE HTML FILE**

   Everything must be embedded:

   * JS
   * CSS
   * WASM if used
   * shaders if used

2. **No server-side code**

   Everything must run in the browser.

3. Computation must remain **lightweight**

   Target devices:

   * laptops
   * tablets
   * smartphones

4. Use **GPU acceleration when available**

   Possible approaches:

   * WebGL
   * WebGPU
   * GPU.js
   * ONNX/WebGPU
   * TensorFlow.js

5. The UI must remain usable during recomputation.

---

# Architecture

Preferred architecture:

```
HTML
 ├── UI (controls)
 ├── Canvas renderer
 └── PSF compute engine
```

Reimplement the **minimal PSF computation pipeline** in JavaScript using:

* FFT.js
* GPU.js
* WebGL shaders

Only replicate the parts required for the demo.

# UI Layout

The UI must have two main parts:

```
+-----------------------------+
| Parameter Controls          |
+-----------------------------+
| Visualization Canvas        |
+-----------------------------+
```

Controls should be collapsible on mobile.

---

# Parameter Controls

Expose parameters similar to PSFCraft:

### Optical System

* optical system class
* optical system version

### Aberrations

Provide sliders for typical aberrations:

* defocus
* astigmatism
* coma
* spherical

Each slider:

```
range: [-1, 1]
step: 0.01
```

### Detector

* sampling / pixel scale
* image size

---

# Visualization Modes

## 1 Default Mode

Display the PSF intensity image.

Options:

* log scale
* linear scale
* scientific colormap
* range control

Render with a **scientific colormap**.

---

## 2 Split Mode

Split the canvas vertically:

```
| LEFT PSF | RIGHT PSF |
```

Each side has **independent parameters**.

Goal: compare two optical configurations.

---

## 3 Aberration Decomposition Mode

Show the PSF contribution of each aberration.

Example layout:

```
Defocus      Astigmatism
Coma         Spherical
Total PSF
```

Each panel recomputes the PSF with **only one aberration active**.

---

# Rendering

Use a **canvas-based renderer**.

Recommended:

* WebGL
* regl
* three.js (minimal usage)

Required features:

* smooth zoom
* pan
* responsive rendering

---

# Performance Requirements

Use:

* cached FFT plans
* memoization of PSF results
* progressive rendering if needed

Target recompute time:

```
< 100 ms
```

---

# Visual Style

Keep the UI **minimal and modern**.

Preferred stack:

* vanilla JS
* or Svelte compiled into single file

Avoid large frameworks.

---

# Output Format

The final deliverable must be:

```
psfcraft-webui.html
```

It must run when opened locally:

```
double click -> works
```

No build step required for the final artifact.

---

# Development Steps

1. Inspect the PSFCraft notebook to extract the minimal PSF pipeline.
2. Implement PSF computation in JS.
3. Create a canvas renderer.
4. Implement parameter controls.
5. Add visualization modes.
6. Optimize performance.
7. Bundle everything into a single HTML file.

---

# Deliverables

Produce:

1. `psfcraft-webui.html`
2. Clear comments explaining:

   * PSF computation
   * aberration model
   * rendering pipeline

---

# Design Goal

The tool should allow a presenter to say:

> “Look how coma changes the PSF”

and demonstrate it interactively in real time.

Prioritize **clarity, speed, and robustness** over full physical realism.
