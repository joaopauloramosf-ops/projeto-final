
# Esta consulta SQL Query 1 busca informações sobre funcionários da tabela "hr.employees"
# incluindo o ID do funcionário, nome, sobrenome, salário, percentual de comissão, 
# nome do departamento e cargo. Ela realiza operações de LEFT JOIN com as tabelas 
#"hr.departments" e "hr.jobs" para obter os nomes dos departamentos e os cargos 
#correspondentes. A consulta filtra os resultados para incluir apenas funcionários que 
#pertencem a um departamento e cujo salário está entre 2000 e 14000.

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

