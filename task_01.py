import random
import time
from LRUCache import LRUCache

def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    hot = [(random.randint(0, n//2), random.randint(n//2, n-1))
           for _ in range(hot_pool)]
    queries = []
    for _ in range(q):
        if random.random() < p_update:        # ~3% запитів — Update
            idx = random.randint(0, n-1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:                                 # ~97% — Range
            if random.random() < p_hot:       # 95% — «гарячі» діапазони
                left, right = random.choice(hot)
            else:                             # 5% — випадкові діапазони
                left = random.randint(0, n-1)
                right = random.randint(left, n-1)
            queries.append(("Range", left, right))
    return queries


def range_sum_no_cache(array, left, right):
    return sum(array[left:right+1])


def update_no_cache(array, index, value):
    array[index] = value


def range_sum_with_cache(array, left, right, cache):
    key = (left, right)
    result = cache.get(key)
    
    if result == -1:  # cache-miss
        result = sum(array[left:right+1])
        cache.put(key, result)
    
    return result


def update_with_cache(array, index, value, cache):
    array[index] = value
    
    keys_to_delete = set()
    for key in list(cache.keys()):
        if key[0] <= index <= key[1]:
            keys_to_delete.add(key)
    
    for key in keys_to_delete:
        cache.delete(key)


def run_queries(array, queries, cache=None):
    sum_function = range_sum_no_cache if cache is None else lambda a, l, r: range_sum_with_cache(a, l, r, cache)
    update_function = update_no_cache if cache is None else lambda a, i, v: update_with_cache(a, i, v, cache)
    for query in queries:
        if query[0] == "Range":
            _, left, right = query
            sum_function(array, left, right)
        else:  # Update
            _, index, value = query
            update_function(array, index, value)


def main():
    # Параметри
    n = 100_000  # розмір масиву
    q = 50_000   # кількість запитів
    cache_capacity = 1000
    
    # Генерація масиву
    print("Генерація масиву та запитів...")
    array_original = [random.randint(1, 100) for _ in range(n)]
    
    # Генерація запитів
    queries = make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03)
    
    print(f"Масив: {n} елементів")
    print(f"Запитів: {q}")
    print(f"Ємність кешу: {cache_capacity}")
    print()
    
    # Тест без кешу
    print("Виконання запитів без кешу...")
    array_no_cache = array_original.copy()
    start_time = time.time()
    run_queries(array_no_cache, queries)
    time_no_cache = time.time() - start_time
    
    # Тест з кешем
    print("Виконання запитів з LRU-кешем...")
    array_with_cache = array_original.copy()
    cache = LRUCache(cache_capacity)
    start_time = time.time()
    run_queries(array_with_cache, queries, cache)
    time_with_cache = time.time() - start_time
    
    # Виведення результатів
    speedup = time_no_cache / time_with_cache if time_with_cache > 0 else 0
    print()
    print("=" * 50)
    print("РЕЗУЛЬТАТИ:")
    print("=" * 50)
    print(f"Без кешу : {time_no_cache:6.2f} с")
    print(f"LRU-кеш  : {time_with_cache:6.2f} с  (прискорення ×{speedup:.1f})")
    print("=" * 50)

if __name__ == "__main__":
    main()