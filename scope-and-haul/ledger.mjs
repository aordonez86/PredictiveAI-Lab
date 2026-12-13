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
