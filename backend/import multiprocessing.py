import multiprocessing

def task():
    print("Child process is running")
if __name__=="__main__":
    p=multiprocessing.process(target=task)
    p.start()
    print("parent process is running")
    p.join()
    print("parent process joined")