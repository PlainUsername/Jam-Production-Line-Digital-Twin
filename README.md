# Digital Twin Prototype for a Jam Production Line

## Project Overview

This project focuses on developing a simulated Digital Twin prototype of the filling and packaging stages of a jam production line.

The aim is to use Python and synthetic operational data to represent production activities, simulate potential machine issues and identify possible inefficiencies that could affect production performance.

The project explores how Digital Twin technology and data analysis can support monitoring, decision-making and improvements in manufacturing efficiency.

## Project Objectives

- Develop a simulated representation of the filling and packaging processes.
- Generate synthetic operational data to represent production activities.
- Simulate potential production issues, including machine downtime and product defects.
- Analyse filling and packaging performance using relevant production indicators.
- Identify potential inefficiencies and recommend possible improvements.

## Technologies Used

- **Python** – For generating and processing synthetic production data.
- **CSV** – For storing simulated operational data and batch summaries.
- **Digital Twin concepts** – To represent and analyse the production processes.
- **Data analysis** – To investigate production performance and identify potential inefficiencies.

## Project Structure

```text
├── jam_filling_packaging_simulation.py
├── jam_filling_packaging_synthetic_data.csv
├── jam_production_batch_summary.csv
└── README.md
```

## Data Description

The project uses synthetic data representing the filling and packaging stages. The data includes variables such as:

- Actual fill quantity
- Filling cycle time
- Jar detection
- Underfilled jars
- Rejected jars
- Missing lids
- Packaging cycle time
- Packaging downtime
- Packaging defects

The data is generated for simulation and analysis purposes. It does not represent measurements collected from an actual industrial production line.

## Project Scope

The project is limited to the filling and packaging stages of a jam production line. Other manufacturing stages are outside the scope of this prototype.

## Limitations

As actual industrial production data and a physical production line are not available for this prototype, synthetic data is used to represent possible operating conditions. Therefore, the results are illustrative and would require validation using real production data before being applied in an industrial environment.

## Expected Outcome

The expected outcome is a simulated Digital Twin prototype that can demonstrate how production data may be used to monitor filling and packaging performance, identify potential problems and support recommendations for improving manufacturing efficiency.