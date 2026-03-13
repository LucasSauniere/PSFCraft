# WebUI Viewer (Outreach & Presentation)

AI: copilot in agent mode with Claude Sonnet 4.6

Methodology: Schuster et al. (2026), Setting SAIL: Leveraging Scientist-AI-Loops for Rigorous Visualization Tools

## Phase 1: Baseline Prototype

prompts:
- initial prompt: phase1_prompt.md
> ceate files at the root of the project
- create a subdir webui to store evething
> webpage with the parameter panel but no image appeared
- bug: no image appeared, there is an error in the js console:
```
Uncaught SyntaxError: missing ] after element list psfcraft-webui.html:492:27note: [ opened at line 492, column 9
```
> fix the error and make the image appear
> changing the parameters change the image
> end of phase 1

screenshot:
![phase1](./end_of_phase_1.png)

## Phase 2: Feature Expansion

prompts:
- single mode issue found:
  - display all parameter value next to the slider
  - wavelength have no effect, make sense since the psf are monochromatic, remove it from the UI
  - colormap : range parameters are missing
  - detector sampling parameter is missing
please fix these issues
> still no value displayed next to the sliders
- the value next to the sliders are still not displayed, here is an example of how to wire the obscuration slider:

```
// Obscuration
wireSlider('sl-obscuration','v-obscuration', v=>v.toFixed(2), v=>{state.obscuration=v;});
```
> OK
- bug: samping parameter: image is displayed only for some values.
with samping 3x, 5x, 6x and 7x, no image is displayed and this error appear in the console:

```
Uncaught TypeError: can't access property 0, cm[lo] is undefined
    applyColormap file:///home/zoubian/Workspace/dispers/psfcraft/webui/psfcraft-webui.html:516
    renderPSF file:///home/zoubian/Workspace/dispers/psfcraft/webui/psfcraft-webui.html:548
    doRender file:///home/zoubian/Workspace/dispers/psfcraft/webui/psfcraft-webui.html:638
    scheduleRender file:///home/zoubian/Workspace/dispers/psfcraft/webui/psfcraft-webui.html:629
    scheduleRender file:///home/zoubian/Workspace/dispers/psfcraft/webui/psfcraft-webui.html:629
    wireSlider file:///home/zoubian/Workspace/dispers/psfcraft/webui/psfcraft-webui.html:732
```
> problem persist, the issue is the behaviour is not the expected one
- change the behaviour, goal off sampling is to show the effect of the detector undersampling, not to oversanple the psf (which cause performace issue by the way).
the parameter should be next the the grid parameter
> OK

TODO:
- debug the split mode
- debug the decpmp mode
- on the bottom bar, Peak SNR always show 1, change the psf normalization to have an integrated flux of 1, so that the peak value is the SNR for a noiseless detector
- feature: diplay the apperture image
- feature: add button to swith between PSF and wavefront display
- feature: simple detector noise: checkbox, default unchecke when check + slider gaussian noise level in e- + slider flux level (to normalize the psf to the flux level) also e-

+ phase 3: Refinement
