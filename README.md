# 3D Cube Stack Builder
A simple 3D game where you drop falling cubes to build the tallest tower possible. This is a 3D game, just stacking single cubes over and over on top of the cube stack. A dynamic 3D stacking game developed using **Python** and **PyOpenGL**. This project was created as part of the **CSE423 (Computer Graphics)** course.

## Team Members
**Section:** 23  
**Group:** 04
| Member | Name | Student ID |
|:-------:|:--------------------------|:-----------:|
| 1 | ASM Najmus Sakib Khan | 21101248 |
| 2 | Md. Jawad Chowdhury | 23201399 |

## Game Overview
The goal of the game is to stack swinging cubes on top of a base to build the tallest tower possible. The game tests your timing and spatial awareness as the cubes swing across the the axes.

### Key Features
* **Progressive Difficulty:** 3 levels with increasing swing speeds and shrinking cube sizes.
* **Dynamic Camera System:** Rotate, zoom, and tilt the camera to get the best angle for your next drop.
* **Visual Feedback:**
    * **Green Grid:** Successful landing.
    * **Red Grid:** Missed drop.
* **Scoring System:** Level-based point multipliers and combo trackers.

---

## Controls

| Key | Action |
| :--- | :--- |
| **Spacebar** | Drop the cube |
| **Arrow Left / Right** | Rotate camera around the tower |
| **Arrow Up / Down** | Move camera height Up/Down |
| **Z / X** | Zoom In / Zoom Out |
| **V** | Reset camera to default view |
| **R** | Restart game |

---

## Requirements & Installation

### Prerequisites
* Python 3.x
* Pip (Python package manager)

### Installation
1.  **Clone the repository:**
    ```bash
    git clone [https://github.com/yourusername/3D-Cube-Stack-Builder.git](https://github.com/yourusername/3D-Cube-Stack-Builder.git)
    cd 3D-Cube-Stack-Builder
    ```
2.  **Install dependencies:**
    ```bash
    pip install PyOpenGL PyOpenGL_accelerate
    ```

3.  **Run the Game:**
    ```bash
    python 3DCubeStackBuilder.py
    ```

---

## Technical Implementation
* **Transformation Pipeline:** Utilizes `glTranslate`, `glScale`, and `glRotate` for real-time 3D object manipulation.
* **Viewing:** Uses `gluPerspective` for 3D depth and `gluLookAt` for a flexible camera orbit system.
* **Collision Detection:** Implements a bounding-box logic to check if the falling cube's $x, y$ coordinates overlap with the top of the tower.
* **Shading:** Simulated face-shading by adjusting color intensity on different vertices to provide depth without complex lighting engines.

---
