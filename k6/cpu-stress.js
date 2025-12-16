import http from 'k6/http';
import { sleep, check } from 'k6';
import { Counter, Gauge, Rate } from 'k6/metrics';

export const options = {
  stages: [
    { duration: '30s', target: 5 },   // Ramp up to 5 users
    { duration: '2m', target: 50 },    // Estabiliza 50 users
    { duration: '1m', target: 100 },   // Pico CPU 100%
    { duration: '1m', target: 5 },     // Scale down
    { duration: '30s', target: 0 },    // End
  ],
  thresholds: {
    http_req_failed: ['rate<0.01'],
    http_req_duration: ['p(95)<500'],
  },
};

const cpuErrors = new Counter('cpu_stress_errors');
const cpuResponseTime = new Gauge('cpu_response_time_ms');
let userId = 0;

export default function () {
  userId += 1;

  // 1. Health check
  let res = http.get(`http://localhost:8080/health`);
  check(res, {
    'cpu health 200': (r) => r.status === 200,
  });

  // 2. CPU STRESS 90% - MÚLTIPLAS REQUISIÇÕES
  for(let i = 0; i < 10; i++) {
    let cpuRes = http.post(`http://localhost:8080/cpu/0.9`);
    check(cpuRes, { 'cpu stress 200': (r) => r.status === 200 });
    if (cpuRes.status !== 200) cpuErrors.add(1);
  }

  cpuResponseTime.add(res.timings.duration);
  sleep(0.5);
}
