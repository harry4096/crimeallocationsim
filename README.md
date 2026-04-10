## Project Overview

Each simulation day:
- A random number of police units (3–8) are placed on a 25x25 grid
- A random number of crimes (1–10) are generated with severity levels:
  - Severity 1 (Immediate)
  - Severity 2 (Priority)
  - Severity 3 (Routine)
- Each police unit can respond to only one crime
- Each grid position can contain only one entity

The system then allocates police to crimes using the strategy.

I based my strategy off of the THRIVE framework that the police in England use:
T - Threat
H - Harm
R - Risk
I - Investigation
V - Vulnerability
E - Engagement

While the simulation does not account for investigation or level of response, it's simplicity allows for a fun, open-ended optimisation problem that I suggest you attempt and build your own strategy for!

This project simulates how police units can be allocated to incidents across a grid-based environment using optimisation techniques.

The goal is to model a simplified emergency response system and compare how different allocation strategies impact outcomes such as response coverage and missed incidents.

I used the way the police rank the severity of an event, 1 being a life threatening event, 2 being a serious but not life threatening event, and 3 being a not serious and not life threatening event.

## Approach

The allocation strategy uses a **priority-based optimisation model**:

1. Crimes are grouped by severity (1 → 2 → 3)
2. For each severity level:
   - The Hungarian algorithm is used to minimise total distance travelled by each police unit
   - Assignments are made using available police only
   - Crimes with a severity of 1 are always prioritised
3. This ensures:
   - Higher priority incidents are always handled first
   - Distance travelled is minimised within each priority group

## Outputs

The simulation runs over 30 days and reports:

- Total crimes generated
- Total crimes assigned
- Total crimes missed
- Missed incidents by severity level
- Average daily performance

Users can also:
- Select a specific day (1–30)
- Visualise:
  - Police positions
  - Crime locations (colour-coded by severity)
  - Assignment paths between police and crimes

## Example Features

- Grid-based simulation environment
- Constraint handling (no overlapping entities)
- Priority-based optimisation
- Interactive day-by-day visualisation
- Performance tracking over multiple runs

---

## Installation

```bash
git clone https://github.com/harry4096/crimeallocationsim.git
cd crimeallocationsim
pip install -r requirements.txt
