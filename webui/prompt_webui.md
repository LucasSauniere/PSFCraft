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
- on the bottom bar, Peak SNR always show 1, change the psf normalization to have an integrated flux of 1, so that the peak value is not always 1, rename it to Peak value
> OK
- feature: add a button to display the aperture image
- feature: add button to display the wavefront map
- issue1: when click on aperture, display the aperture image but there is no PSF button, clicking again on apperture, the PSF image is displayed. This is confusing, change the behaviour to have 3 buttons: PSF, aperture and wavefront, clicking on each button display the corresponding image
  issue2: when click on the wavefront button, the aperture image is displayed and not the wavefront image
> OK
- feature: simple detector noise: checkbox, default unchecke when check + slider gaussian noise level in e- + slider flux level (to normalize the psf to the flux level) also e-
- the image was moved in the left panel and is not in the main canvas anymore
- the image is not square anymore
> OK
- when reload the page, the parameters used to simulate the image are reset but the parameters value displayed next to the sliders are not updated, this is confusing, make sure that when the page is reloaded, the parameters value displayed next to the sliders are updated to match the default parameters used for the simulation
- ok except for Aperture, Colormap and Grid size, the value next to the sliders are not updated on page reload
- it works for the slider but not for the select list
> OK

debug the split mode

- in the split mode, open a second panel on the right with all the parameters to set the psf on the right
- the new panel is in the middle of the image display. It should be on the right of the image display
- the right panel is different from the left panel, if should have the design of the left panel (full height) 
- split the image in the middle, left side show the left part of the psf with the parameters of the left panel, right side show the right part of the psf with the parameters of the right panel
- instead resize the image, crop it to show only the left part of the psf on the left and only the right part of the psf on the right
- bug: the left image shows the right part of the psf and the right image shows the left part of the psf, it is inverted
- remove the white line in the middle of the image, superpose a divider on the image to show the separation between the left and right part of the psf, make sure that the divider is always in the middle of the image even when the window is resized
- the aperture and wavefront buttons have no effect in the split mode, make sure that when click on the aperture button, the aperture image is displayed for both left and right part of the psf, and when click on the wavefront button, the wavefront image is displayed for both left and right part of the psf
> OK

debug the decomp mode

- the expected behaviour of the decomp mode is to show the decomposition of the psf on the Zernike modes, the defocus image should show a psf with the defocus aberration at the defocus parameter value and all the other aberration to a zero value, the coma image should show a psf with the coma aberration at the coma parameter value and all the other aberration should be removed ...
- reduce the size of the image in the decomp mode to have a better visibility of the different modes
- reorganize image: 4 columns 2 lines
> OK

## Phase 3: Refinement

prompts:
- initial prompt: prompt_webui_phase3.md
- review the CI: build system was upadted to copy the webui file in the public directory, make sure that the CI is updated to reflect this change