import random
import timeit
import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# quick sort çok derin özyinelemeli çalışabilir, limit artırıyoruz
sys.setrecursionlimit(10**7)

# algoritmalar
# insertion sort: küçük verilerde hızlı, büyük veride yavaş (O(n^2))
def insertion_sort(arr):
    a = arr.copy()  # orijinali bozmamak için kopya
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
    return a

# merge sort: böl ve yönet (O(n log n)), ek bellek kullanır
def merge_sort(arr):
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    return merge(left, right)

def merge(left, right):
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i]); i += 1
        else:
            result.append(right[j]); j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result

# heap sort: yığın kullanır, hızlıdır, ek bellek gerekmez (O(n log n))
def heap_sort(arr):
    a = arr.copy()
    n = len(a)
    def heapify(n, i):
        largest = i
        l, r = 2 * i + 1, 2 * i + 2
        if l < n and a[l] > a[largest]: largest = l
        if r < n and a[r] > a[largest]: largest = r
        if largest != i:
            a[i], a[largest] = a[largest], a[i]
            heapify(n, largest)
    for i in range(n // 2 - 1, -1, -1): heapify(n, i)
    for i in range(n - 1, 0, -1):
        a[0], a[i] = a[i], a[0]
        heapify(i, 0)
    return a

# quick sort: pivot seçip böl ve yönet (ortalama O(n log n))
def quick_sort(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return quick_sort(left) + middle + quick_sort(right)

# verileri üret
# random veri: ortalama durum
def generate_random(n): 
    return [random.randint(0, n) for _ in range(n)]

# sorted veri: bazı algoritmalar için en iyi durum
def generate_sorted(n): 
    return list(range(n))

# reverse sorted: bazı algoritmalar için en kötü durum
def generate_reverse_sorted(n): 
    return list(range(n, 0, -1))

# kısmen sıralı: %10 bozuk veri, gerçek dünya senaryosu
def generate_partially_sorted(n):  
    arr = list(range(n))
    for _ in range(n // 10):
        i, j = random.randint(0, n - 1), random.randint(0, n - 1)
        arr[i], arr[j] = arr[j], arr[i]
    return arr

# ölçüm
def measure_time(func, data, repeat=2, number=1):
    # fonksiyonu zamanla ve ortalama süreyi döndür
    stmt = lambda: func(data)
    times = timeit.repeat(stmt, repeat=repeat, number=number)
    return sum(times) / len(times)

# algoritmalar ve veri üreticileri
algorithms = {"Insertion Sort": insertion_sort, "Merge Sort": merge_sort, 
              "Heap Sort": heap_sort, "Quick Sort": quick_sort}

data_generators = {"Random": generate_random, "Sorted": generate_sorted, 
                   "Reverse": generate_reverse_sorted, "Partially Sorted": generate_partially_sorted}

results = []

# döngü
for alg_name, alg_func in algorithms.items():
    for data_name, data_func in data_generators.items():
        # quick sort reverse veri ile çalıştırılmayacak
        if alg_name == "Quick Sort" and data_name == "Reverse": continue

        # insertion sort büyük verilerde yavaş, boyut sınırı
        if alg_name == "Insertion Sort":
            current_sizes = [1_000, 5_000, 10_000, 15_000]
        else:
            current_sizes = [1_000, 10_000, 100_000, 300_000, 500_000]

        for n in current_sizes:
            data = data_func(n)
            t = measure_time(alg_func, data)
            results.append({"Algorithm": alg_name, "Data Type": data_name, "Size": n, "Time": t})

# sonuç
df_results = pd.DataFrame(results)
# pivot tablo ile algoritmaları karşılaştır
pivot = df_results.pivot_table(values="Time", index=["Data Type", "Size"], columns="Algorithm")
print(pivot)
import numpy as np

# büyüme oranları
for data_type in data_types:
    print(f"\n=== {data_type} veri tipi ===")
    for alg_name in algorithms.keys():
        subset = df_results[(df_results["Algorithm"] == alg_name) & (df_results["Data Type"] == data_type)]
        subset = subset.sort_values("Size")
        sizes = subset["Size"].values
        times = subset["Time"].values
        if len(sizes) < 2:  # veri yoksa atla
            continue
        # ardışık oranları hesapla
        growth_rates = times[1:] / times[:-1]  # t(n2)/t(n1)
        for i in range(len(growth_rates)):
            print(f"{alg_name}: {sizes[i]}→{sizes[i+1]} = {growth_rates[i]:.2f} kat artış")

# grafik
data_types = ["Random", "Reverse", "Partially Sorted", "Sorted"]
colors = {"Insertion Sort": "blue", "Merge Sort": "green", "Heap Sort": "red", "Quick Sort": "orange"}

for data_type in data_types:
    plt.figure(figsize=(10, 6))
    for alg_name in algorithms.keys():
        # ilgili algoritma ve veri tipini al
        subset = df_results[(df_results["Algorithm"] == alg_name) & (df_results["Data Type"] == data_type)]
        subset = subset.sort_values("Size")
        if subset.empty:
            continue  # veri yoksa atla
        plt.plot(subset["Size"], subset["Time"], marker='o', color=colors[alg_name], linestyle='-', label=alg_name)
    
    # log-log ölçeği ile n ve zamanı daha net gör
    plt.xscale("log")
    plt.yscale("log")
    plt.xlabel("girdi boyutu (n)")
    plt.ylabel("zaman (saniye)")
    plt.title(f"algoritmaların performansı ({data_type} veri)")
    plt.legend()
    plt.grid(True, which="both", ls="--")
    plt.show()
