const database = new Promise((resolve, reject) => {
  const request = indexedDB.open('scope-haul-v3', 1);
  request.onupgradeneeded = () => request.result.createObjectStore('jobs', { keyPath: 'id' });
  request.onsuccess = () => resolve(request.result);
  request.onerror = () => reject(request.error);
});

export async function readJobs() {
  const db = await database;
  return new Promise((resolve, reject) => {
    const request = db.transaction('jobs').objectStore('jobs').getAll();
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
}

export async function save(job) {
  const db = await database;
  return new Promise((resolve, reject) => {
    const transaction = db.transaction('jobs', 'readwrite');
    const store = transaction.objectStore('jobs');
    const request = store.get(job.id);
    transaction.onabort = () => reject(transaction.error ?? Error('Job already exists or changed. Reload before editing.'));
    transaction.oncomplete = () => resolve();
    request.onsuccess = () => {
      if (request.result?.revision !== job.revision) return transaction.abort();
      store.put({ ...job, revision: (job.revision ?? 0) + 1 });
    };
  });
}

export async function restore(jobs) {
  const db = await database;
  return new Promise((resolve, reject) => {
    const tx = db.transaction('jobs', 'readwrite');
    const store = tx.objectStore('jobs');
    tx.oncomplete = () => resolve();
    tx.onabort = () => reject(Error('Local edits detected / Hay cambios locales'));
    const existing = store.getAll();
    existing.onsuccess = () => {
      const incoming = new Map(jobs.map(job => [job.id, job]));
      for (const old of existing.result) {
        const next = incoming.get(old.id);
        if (!next || next.revision < old.revision ||
            (next.revision === old.revision && JSON.stringify(next) !== JSON.stringify(old))) {
          tx.abort();
          return;
        }
      }
      for (const job of jobs) store.put(job);
    };
  });
}
