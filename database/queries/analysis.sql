SELECT technique,count(*),round(avg(planning_hours),2) AS mean_hours,round(avg(wait_days),2) AS mean_wait_days FROM workflow_analytics GROUP BY technique;
SELECT linac_id,date_trunc('month',measured_on) AS month,avg(value),count(*) FILTER (WHERE outside_tolerance) AS failures FROM qa_analytics WHERE test='output_deviation_pct' GROUP BY 1,2 ORDER BY 1,2;
SELECT site,technique,avg(value) AS mean_d95_pct FROM dosimetry_analytics WHERE structure='PTV' AND metric='D95' GROUP BY 1,2;
SELECT plan_id,planning_hours,avg(planning_hours) OVER(PARTITION BY technique) AS technique_mean FROM workflow_analytics;
