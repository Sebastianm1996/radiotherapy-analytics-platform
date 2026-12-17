# Data dictionary

| Table | Grain | Key fields / units |
|---|---|---|
| patients | patient | id, birth_year |
| diagnoses | diagnosis | patient_id, site |
| courses | course | diagnosis_id, prescribed_gy (Gy), fractions |
| plans | plan | course_id, linac_id, technique, ptv_cc (cm³), monitor_units, reoptimized |
| workflow | plan | timestamps, chronological stages |
| fractions | plan/fraction | delivered_at, dose_gy (Gy) |
| dose_metrics | plan/structure/metric | value, unit (%Rx or Gy) |
| linacs | machine | id, name |
| qa_results | measurement | measured_on, test, signed deviation, tolerance in test units |
| maintenance | incident | started_at, downtime_hours |
| patient_qa | plan | gamma_pass_pct (synthetic, no specified gamma protocol) |

QA tolerances are illustrative simulation parameters, not clinical recommendations. Planning hours are elapsed hours, not active labor. Maintenance incidents are not a complete uptime log.

```mermaid
erDiagram
 patients ||--o{ diagnoses : has
 diagnoses ||--o{ courses : has
 courses ||--o{ plans : has
 linacs ||--o{ plans : assigned
 plans ||--|| workflow : tracks
 plans ||--o{ fractions : delivers
 plans ||--o{ dose_metrics : measures
 plans ||--o| patient_qa : checks
 linacs ||--o{ qa_results : measures
 linacs ||--o{ maintenance : records
```
