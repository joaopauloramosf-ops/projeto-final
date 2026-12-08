
--Esta consulta SQL Query 1 busca informações sobre funcionários da tabela "hr.employees"
-- incluindo o ID do funcionário, nome, sobrenome, salário, percentual de comissão, 
-- nome do departamento e cargo. Ela realiza operações de LEFT JOIN com as tabelas 
--"hr.departments" e "hr.jobs" para obter os nomes dos departamentos e os cargos 
--correspondentes. A consulta filtra os resultados para incluir apenas funcionários que 
--pertencem a um departamento e cujo salário está entre 2000 e 14000.

SELECT
    e.employee_id,
    e.first_name,
    e.last_name,
    e.salary,
    e.commission_pct,
    CASE
        WHEN d.department_name IS NULL
         AND e.commission_pct IS NOT NULL
         AND j.job_title = 'Sales Representative'
            THEN 'Sales'
        ELSE d.department_name
    END AS department_name,
    j.job_title
FROM hr.employees e
LEFT JOIN hr.departments d
    ON e.department_id = d.department_id
LEFT JOIN hr.jobs j
    ON e.job_id = j.job_id
WHERE e.salary > 2000
  AND e.salary < 14000;


-- Esta consulta SQL Query 2 busca informações sobre funcionários da tabela "hr.employees",
-- incluindo o ID do funcionário, nome, sobrenome, salário, nome do departamento, cidade,
-- estado/província, nome do país e nome da região. Ela realiza operações de LEFT JOIN
-- com as tabelas "hr.departments", "hr.locations", "hr.countries" e "hr.regions" para
-- obter os dados de localização e regionalização correspondentes, filtrando os resultados
-- para incluir apenas registros com nome de região preenchido.

SELECT
    e.employee_id,
    e.first_name,
    e.last_name,
    e.salary,
    j.job_title,
    d.department_name,
    l.city,
    l.state_province,
    c.country_name,
    r.region_name
FROM hr.employees e
LEFT JOIN hr.jobs j
    ON e.job_id = j.job_id
LEFT JOIN hr.departments d
    ON e.department_id = d.department_id
LEFT JOIN hr.locations l
    ON d.location_id = l.location_id
LEFT JOIN hr.countries c
    ON l.country_id = c.country_id
LEFT JOIN hr.regions r
    ON c.region_id = r.region_id
WHERE r.region_name IS NOT NULL;