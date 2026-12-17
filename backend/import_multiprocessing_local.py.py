import multiprocessing

def task():
    print("Child process is running")

if __name__ == "__main__":
    p = multiprocessing.Process(target=task)
    p.start()
    print("Parent process is running")
    p.join()
    print("Parent process joined")