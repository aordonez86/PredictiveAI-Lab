import { schedule, reconcile, dispatch } from './operations.mjs';
import { estimate } from './estimator.mjs';

export function pilot(input, delay = 1) {
  const quote = estimate(input);
  const tasks = [
    { id: 'Delivery', days: 1, after: [] },
    { id: 'Removal', days: 1, after: [] },
    { id: 'Installation', days: 2, after: ['Delivery', 'Removal'] },
  ];
  const lines = [
    { id: 'Materials', budget: quote.materials, change: 10000, actual: quote.materials + 12000 },
    { id: 'Labor', budget: quote.labor, change: 0, actual: quote.labor + 8000 },
    { id: 'Delivery', budget: quote.delivery, change: 0, actual: quote.delivery },
    { id: 'Disposal', budget: quote.disposal, change: 0, actual: quote.disposal },
  ];
  const orders = [1, 2, 3].map(stop => ({
    id: 'Order ' + stop, stop, load: 2, open: 0, close: 90, service: 5,
  }));
  const matrix = [[0, 10, 12, 14], [10, 0, 2, 4], [12, 2, 0, 2], [14, 4, 2, 0]];
  return {
    baseline: schedule(tasks),
    revised: schedule(tasks, { Delivery: delay }),
    costs: reconcile(lines),
    solo: dispatch(orders, 6, 120, matrix, false),
    pooled: dispatch(orders, 6, 120, matrix),
  };
}
