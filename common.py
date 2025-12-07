import os
import logging
from datetime import datetime
import traceback
import sys

def setup_logger(log_dir,logfn_prefix,loglevel): 
    os.makedirs(log_dir,exist_ok=True)

    logfn = "_".join([
        logfn_prefix,
        datetime.now().strftime("%Y%m%d_%H%M%S")
    ]) + ".log"
    logpath = os.path.join(log_dir,logfn)

    rootlogger = logging.getLogger()
    rootlogger.setLevel(loglevel)

    logFormatter = logging.Formatter('%(asctime)s [%(name)s] [%(threadName)s] [%(levelname)s] %(message)s')
    consoleHeader = logging.StreamHandler()
    consoleHeader.setFormatter(logFormatter)

    fileHandler = logging.FileHandler(logpath)
    fileHandler.setFormatter(logFormatter)

    rootlogger.addHandler(fileHandler)
    rootlogger.addHandler(consoleHeader)

    sys.excepthook = myexcepthook

    return logfn

    
def myexcepthook(type, value, tracebackobj, oldhook=sys.excepthook):
    logging.error("出现了意外错误，以下为详细信息：")
    logging.error("".join(traceback.format_exception(type,value,tracebackobj)))
    # oldhook(type, value, tracebackobj)
    
    logging.error("请按回车键继续....")
    input()
    sys.exit(0)
