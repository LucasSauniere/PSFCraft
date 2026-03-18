# Task: Finalization, Refactoring, and Documentation of PSFCraft WebUI

The PSFCraft WebUI has already been implemented.
Your task is to perform the **final quality pass** before release.

Focus on:

* code quality
* maintainability
* documentation
* CI deployment

Do **not introduce new features** unless necessary for correctness or maintainability.

---

# 1 — Code Review

Perform a full review of the WebUI implementation.

Objectives:

* identify duplicated logic
* simplify complex code
* improve structure
* remove dead code
* ensure consistent naming

Improve:

* variable names
* function naming
* file organization
* comments where needed

Prefer **small pure functions** and **clear separation of responsibilities**.

---

# 2 — Code Standardization

Ensure consistent coding standards across the project.

Apply the following guidelines:

### JavaScript

* consistent indentation (2 spaces)
* consistent naming style

  * `camelCase` for variables and functions
  * `PascalCase` for classes
* avoid global variables
* use `const` and `let` instead of `var`
* prefer modern ES6+ syntax

### Structure

Ensure clear separation between:

```
UI logic
PSF computation
rendering
state management
```

---

# 3 — Refactor for Maintainability

Improve maintainability by:

* extracting reusable functions
* isolating the PSF computation logic
* isolating rendering logic
* isolating UI controls

Add lightweight internal documentation where needed.

Goal:

A new contributor should quickly understand:

* where PSF computation happens
* where UI state is handled
* where rendering happens

---

# 4 — Main Project Documentation

Update the root file:

```
README.md
```

Add a **short section describing the WebUI**.

Content to include:

### Section: PSFCraft WebUI

Explain briefly:

* purpose of the WebUI
* that it is a **single static HTML file**
* that it runs **entirely client-side**
* that it is intended for **presentations and outreach**

Include:

* a short feature list
* a screenshot placeholder
* the link where it will be deployed (`/webui`)

Example usage:

```
Open public/webui/index.html in a browser
```

Keep this section concise.

---

# 5 — Detailed WebUI Documentation

Create or update:

```
./webui/README.md
```

This documentation should explain the WebUI in more detail.

Include the following sections:

### Overview

Purpose of the tool and relation to PSFCraft.

### Features

Describe:

* PSF visualization
* parameter control
* split comparison mode
* aberration decomposition

### Architecture

Explain the structure of the WebUI:

```
UI
PSF engine
renderer
state management
```

### How PSF Computation Works

Briefly describe:

* how the PSF is generated
* what approximations are used
* how aberrations are modeled

### Performance Notes

Explain how the implementation remains fast:

* GPU usage (if applicable)
* caching
* lightweight computations

### Development Notes

Explain how to modify:

* parameters
* visualization modes
* rendering options

---

# 6 — CI Pipeline Review

Review the existing CI configuration.

File to inspect:

```
.gitlab-ci.yml
```

Objectives:

* simplify where possible
* ensure reproducibility
* ensure the WebUI is deployed correctly

---

# 7 — Deploy WebUI in GitLab Pages

Update the deploy stage so the static WebUI is published.

During the deploy step:

Copy the WebUI files into the GitLab Pages public directory:

```
public/webui
```

Example expected structure after deploy:

```
public/
  webui/
    index.html
```

Ensure the WebUI becomes accessible at:

```
https://<gitlab-pages-domain>/webui
```

---

# 8 — Final Verification

Before finishing:

Verify that:

* the WebUI still runs correctly
* the page works when opened locally
* documentation is clear
* CI pipeline passes
* deployment publishes the WebUI correctly

---

# Deliverables

The final changes should include:

* refactored WebUI code
* improved code structure
* updated `README.md`
* detailed `webui/README.md`
* updated `.gitlab-ci.yml`
* working GitLab Pages deployment

Focus on **clarity, maintainability, and long-term usability**.
