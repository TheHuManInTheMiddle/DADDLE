D.A.D.D.L.E. — Drag And Drop Detect Launch Event

D.A.D.D.L.E. reads. AI thinks. D.A.D.D.L.E. moves.
D.A.D.D.L.E. is a lightweight, standalone desktop drop-zone and living scene engine (444 × 790 px) accompanied by D.A.D.D.L.E. Studio, a local browser-based visual creator tool.
Drop a file onto the scene on your desktop: D.A.D.D.L.E. classifies whether it is permitted, moves it safely into a managed file lifecycle (crater → wreckage → Recycle Bin), writes clean metadata for external local tools like G.A.M.E. B.R.I.D.G.E., and renders a calm, living environment that shifts with the seasons, time of day, weather, and subtle ambient events.

The Idea

Desktop file tools usually end up as either invisible scripts with zero visual feedback or cloud-connected suites that inspect, upload, or alter your files behind your back.
D.A.D.D.L.E. keeps every responsibility strictly separated:
See it → Drop it → Teleport it → Clean it up → Customize the world

Safe Lifecycle Teleportation

• Accepted files are moved into Desktop/crashsite/crater/ and stamped with the interaction timestamp (never altering the file's own timestamps).
• Blocked items (folders, archives such as .zip/.7z, and executables such as .exe/.bat/.ps1) are rejected and never touched.
• Automatic cleanup: Files age from crater to wreckage after 30 days, and from wreckage to the system Recycle Bin after another 7 days — never permanently deleted by default.
• Zero content snooping: D.A.D.D.L.E. never inspects the contents of your files and never executes AI actions on its own.

Included Creator Tool: D.A.D.D.L.E. Studio

You do not need animation software, coordinate math, or coding experience to customize the scene or add new events.
D.A.D.D.L.E. Studio (daddle_studio/) runs locally on 127.0.0.1 in your browser and lets you prepare seasonal backgrounds (444 × 790 px), generate multi-stage weather cycles, and export self-contained RGBA sprite sheets (444*N × 790 px) that drop straight into daddle_app/assets/ with zero code changes.
For technical architecture, coordinate maps, and asset specifications, see daddle_app/daddle_manual.md and daddle_studio/AI_MANUAL.md.

Installation & Releases

The source code is available directly in this repository (daddle_app/ and daddle_studio/).
A Windows Installer is available through the project's Releases with two installation options:
1. D.A.D.D.L.E. (Standard): Installs the desktop application, hemisphere configuration, seasonal backgrounds, and the original scene.
2. D.A.D.D.L.E. + D.A.D.D.L.E. Studio (Creator Edition): Installs both the desktop application and the local browser-based Studio + AI_MANUAL.md so you can create and remix your own scenes and animations.

My Perspective (the real README)

I use a cross-platform AI methodology, working across multiple AI platforms and tools and using each where it adds value.
My workflow is human-led and AI-augmented. I use AI and other tools for ideas, research, coding, testing, documentation, visual work, or whatever a project requires.
My methodology demonstrates that meaningful development is possible using unpaid AI tools. Paid tools are neither required nor excluded.
My projects are examples of what I have been able to create from this perspective, not a prescription for how others should work.
I release my projects as open source as part of my ecosystem, making them and their development approach available for others to explore, use, learn from, or develop further. Open source is part of my ecosystem, not a requirement for anyone else using or building upon my work.
Just as importantly, I want this approach to encourage people to try their own creativity without feeling pressured to achieve a particular result. You might want to write code, paint, make music, build something, or simply experiment. If it is interesting and enjoyable, that can be reason enough to start.
The purpose is not to prescribe a way of working, but to demonstrate what was made possible from this perspective.

📄 License

This project is licensed under the MIT License.
A note about the project:
Open source is part of my ecosystem. This project is shared openly so that others can use it, inspect it, modify it, learn from it, and build upon it.
A note about the methodology:
This project is an example of what I have created from my own perspective and methodology. You are free to use it in your own way; my approach is not a requirement for using or building upon this project.
The full MIT License is reproduced below:
text
Copyright (c) 2026 TheHuManInTheMiddle

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.