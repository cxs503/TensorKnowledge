\set json `cat /root/tp-agent/work/m29105/docs/m29105/evidence.json`
INSERT INTO tensor_maturity_verdicts (repo, scope, mission_id, level, evidence, verdict_by)
VALUES ('TensorKnowledge', 'm19521 KPI-KB-VERIFY-RATE', 29105, 4, :'json'::jsonb, 'board-audit')
RETURNING id, repo, scope, mission_id, level, verdict_by, gate_state;
