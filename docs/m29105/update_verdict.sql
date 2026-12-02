\set json `cat /root/tp-agent/work/m29105/docs/m29105/evidence.json`
UPDATE tensor_maturity_verdicts SET evidence = :'json'::jsonb WHERE id = 949;
SELECT id, level, gate_state, jsonb_object_keys(evidence) AS k FROM tensor_maturity_verdicts WHERE id = 949;
