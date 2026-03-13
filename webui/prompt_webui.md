# WebUI Viewer (Outreach & Presentation)

## Phase 1

The foundation of the framework is the Scientific Concept
rather than a preexisting software architecture. The scientist’s
first task is to establish the underlying scientific principles,
defining the intended goal (e.g., visualization vs. sandbox tool),
and any major constraints. These include not only theoretical
limitations, such as conservation of energy or governing equa-
tions, but also practical boundaries like realistic runtimes for
effective use. The primary goal of this phase is to rapidly gen-
erate first visuals from basic concepts, prioritizing a functional
prototype over a fully optimized application. Based on these
prompted constraints and concepts, the AI generates the initial
pipeline. While a single prompt can sometimes suffice, this step
typically requires several iterations to refine the first visually
correct prototype.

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

