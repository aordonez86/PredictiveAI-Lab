export function schedule(tasks, delays = {}) {
  const pending = new Map(tasks.map(task => [task.id, task]));
  const planned = new Map();
  if (pending.size !== tasks.length) throw new Error('Duplicate task ID.');
  for (const task of tasks) {
    if (!task.after.every(id => pending.has(id))) throw new Error('Unknown predecessor.');
  }
  for (const [id, delay] of Object.entries(delays)) {
    if (!pending.has(id) || !Number.isSafeInteger(delay) || delay < 0) {
      throw new Error('Invalid task delay.');
    }
  }
  while (pending.size) {
    const ready = [...pending.values()].filter(task => task.after.every(id => planned.has(id)));
    if (!ready.length) throw new Error('Dependency cycle.');
    for (const task of ready) {
      if (!Number.isSafeInteger(task.days) || task.days < 1) throw new Error('Invalid duration.');
      const start = Math.max(0, ...task.after.map(id => planned.get(id).finish)) + (delays[task.id] ?? 0);
      planned.set(task.id, { id: task.id, start, finish: start + task.days });
      pending.delete(task.id);
    }
  }
  return [...planned.values()];
}

export function reconcile(lines) {
  return lines.map(line => {
    const { budget, change, actual } = line;
    if (![budget, change, actual, budget + change].every(Number.isSafeInteger) ||
        budget < 0 || actual < 0 || budget + change < 0) throw new Error('Invalid cents.');
    return { ...line, revised: budget + change, variance: actual - budget - change };
  });
}

export function dispatch(orders, capacity, end, matrix, consolidate = true) {
  if (orders.length > 5) throw new Error('Use at most five orders.');
  const leg = (from, to) => matrix[from][to];
  let best;
  function search(left, trips, clock, miles, emptyMiles, dropped) {
    if (!left.length && (!best || dropped.length < best.unassigned.length ||
        (dropped.length === best.unassigned.length &&
          (miles < best.miles || (miles === best.miles && emptyMiles < best.emptyMiles))))) {
      best = { trips, miles, emptyMiles, unassigned: dropped, lateStops: 0 };
    }
    for (const order of left) {
      const rest = left.filter(other => other !== order);
      search(rest, trips, clock, miles, emptyMiles, [...dropped, order.id]);
      extend([order], rest, 0, 0, clock, 0, []);
    }
    function extend(route, remaining, previous, load, time, distance, stops) {
      const order = route.at(-1);
      const stop = order.stop;
      const arrival = Math.max(order.open, time + leg(previous, stop));
      const finish = arrival + order.service;
      const totalLoad = load + order.load;
      const outbound = distance + leg(previous, stop);
      const back = leg(stop, 0);
      if (totalLoad > capacity || finish > order.close || finish + back > end) return;
      const visits = [...stops, { id: order.id, arrival }];
      search(remaining, [...trips, visits], finish + back, miles + outbound + back, emptyMiles + back, dropped);
      if (consolidate) {
        for (const next of remaining) {
          extend([...route, next], remaining.filter(other => other !== next), stop, totalLoad, finish, outbound, visits);
        }
      }
    }
  }
  search(orders, [], 0, 0, 0, []);
  return best;
}
