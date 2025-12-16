import http from 'k6/http';
import { sleep, check } from 'k6';
import { Counter, Gauge } from 'k6/metrics';

export const options = {
  stages: [
    { duration: '1m', target: 10 },   // 10 users
    { duration: '3m', target: 25 },   // 25 users = 90% MEM
    { duration: '1m', target: 10 },   // Scale down
    { duration: '30s', target: 0 },
  ],
};

const memErrors = new Counter('mem_stress_errors');
const memResponseTime = new Gauge('mem_response_time_ms');

export default function () {
  // 1. Health check
  let res = http.get(`http://localhost:8081/health`);
  check(res, { 'mem health 200': (r) => r.status === 200 });

  // 2. MEMORY STRESS 400MB cada pod
  let memRes = http.post(`http://localhost:8081/mem/400`);
  check(memRes, { 'mem stress 200': (r) => r.status === 200 });

  if (memRes.status !== 200) memErrors.add(1);
  memResponseTime.add(memRes.timings.duration);

  sleep(1.0);
}
