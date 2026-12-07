# Project STAR: the Tennessee class-size experiment

Student-level public-access file of Project STAR (Student/Teacher Achievement Ratio), stored as `raw/STAR.csv`: the CSV conversion by Rdatasets of the `STAR` data frame in the R package AER, at Rdatasets commit `1dcc2bf5f955cc1224a3e1307256e1fe86b68dae`.

From 1985-86, students entering kindergarten in 79 Tennessee schools were randomly assigned within their school to a small class (13 to 17 students), a regular class (22 to 25) or a regular class with a full-time aide, and teachers were randomly assigned to classes. The experiment followed the cohort to third grade (1988-89), adding students who joined the schools later. The file has one row per student (11,598) in wide format: class type, reading and mathematics scaled scores of the Stanford Achievement Test, free-lunch status, school type and identifiers, and teacher degree, career-ladder level, experience and ethnicity, for each grade, plus gender, ethnicity and birth quarter.

Things to know before using it:

* A per-grade column is empty when the student was not in a STAR class that year. 6,325 students have a kindergarten class type. 5,273 joined in grades 1 to 3.
* Students in regular and regular-with-aide classes were re-randomised between those two types after kindergarten, and some students changed class type later. Analyses of the experiment usually use the class type at entry.
* There is no class or teacher identifier, so clustering at the class level is not possible from this file. The school identifier is there.

Licence: the AER package is GPL (>= 2). Cite the Project STAR dataset (Achilles et al. 2008, Harvard Dataverse, doi:10.7910/DVN/SIWH9F) and Stock and Watson (2007).

First consumer: `Medium-Blog/star-subgroup-multiplicity`.
