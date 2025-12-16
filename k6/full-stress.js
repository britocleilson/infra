import http from 'k6/http';
import { sleep, check, group } from 'k6';

export const options = {
  stages: [
    { duration: '30s', target: 2 },  // Warmup
    { duration: '3m', target: 20 },  // Stress total
    { duration: '1m', target: 5 },   // Cool down
    { duration: '30s', target: 0 },
  ],
};

export default function () {
  group('CPU Stress', () => {
    let res = http.post(`http://localhost:8080/cpu/0.95`);
    check(res, { 'CPU 95%': (r) => r.status === 200 });
    sleep(0.2);
  });

  group('Memory Stress', () => {
    let res = http.post(`http://localhost:8081/mem/450`);
    check(res, { 'MEM 450MB': (r) => r.status === 200 });
    sleep(0.5);
  });

  group('Message Flow', () => {
    http.get(`http://localhost:8080/send_msg`);
    http.get(`http://localhost:8082/stats`);
    sleep(0.1);
  });
}
