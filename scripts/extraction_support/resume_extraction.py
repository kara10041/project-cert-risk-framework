#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Step 1(주 단위 분리)은 이미 DataByWeek/ 에 완료되어 있으므로 건너뛰고,
# Step 2~4 만 다시 실행하는 재개용 스크립트.
# feature_extraction.py 와 같은 폴더(r4.2 안)에 두고 실행하세요.

import os, sys, time
import pandas as pd
from joblib import Parallel, delayed

# 원본 스크립트의 함수들을 그대로 재사용
from feature_extraction import (
    get_mal_userdata, process_week_num, get_u_features_dicts, to_csv
)

if __name__ == "__main__":
    dname = os.getcwd().split('/')[-1]
    if dname not in ['r4.1', 'r4.2', 'r6.2', 'r6.1', 'r5.1', 'r5.2']:
        raise Exception('r4.2 같은 CERT 데이터 폴더 안에서 실행하세요.')

    # 이미 있는 폴더라 exist_ok=True 로 만들어 FileExistsError 방지
    for x in ["tmp", "ExtractedData", "DataByWeek", "NumDataByWeek"]:
        os.makedirs(x, exist_ok=True)

    # DataByWeek 가 실제로 채워져 있는지 최소 확인 (Step 1 산출물)
    n_week_files = len([f for f in os.listdir("DataByWeek") if f.endswith(".pickle")])
    if n_week_files == 0:
        raise Exception("DataByWeek 가 비어 있습니다. Step 1 부터 다시 돌려야 합니다.")
    print(f"DataByWeek 확인: {n_week_files}개 주간 파일 존재 → Step 1 건너뜀")

    subsession_mode = {'nact': [25, 50], 'time': [120, 240]}
    numCores = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    numWeek = 73 if dname in ['r4.1', 'r4.2'] else 75

    # ---- Step 2: 정답(라벨) 로딩. answers/insiders.csv 가 있어야 함 ----
    st = time.time()
    users = get_mal_userdata(dname)
    print(f"Step 2 - Get user list - done. ({(time.time()-st)/60:.2f} min)")

    # ---- Step 3: 행위를 수치화하여 NumDataByWeek 에 저장 ----
    st = time.time()
    Parallel(n_jobs=numCores)(
        delayed(process_week_num)(i, users, data=dname) for i in range(numWeek)
    )
    print(f"Step 3 - Convert to numerical - done. ({(time.time()-st)/60:.2f} min)")

    # ---- Step 4: week/day/session CSV 로 추출 ----
    st = time.time()
    for mode in ['week', 'day', 'session']:
        weekRange = list(range(0, numWeek)) if mode in ['day', 'session'] else list(range(1, numWeek))
        (ul, uf_dict, list_uf) = get_u_features_dicts(users, data=dname)

        Parallel(n_jobs=numCores)(
            delayed(to_csv)(i, mode, dname, ul, uf_dict, list_uf, subsession_mode)
            for i in weekRange
        )

        all_csv = open('ExtractedData/' + mode + dname + '.csv', 'a')
        towrite = pd.read_pickle("tmp/" + str(weekRange[0]) + mode + ".pickle")
        towrite.to_csv(all_csv, header=True, index=False)
        for w in weekRange[1:]:
            towrite = pd.read_pickle("tmp/" + str(w) + mode + ".pickle")
            towrite.to_csv(all_csv, header=False, index=False)

        if mode == 'session' and len(subsession_mode) > 0:
            for k1 in subsession_mode:
                for k2 in subsession_mode[k1]:
                    all_csv = open('ExtractedData/' + mode + k1 + str(k2) + dname + '.csv', 'a')
                    towrite = pd.read_pickle('tmp/' + str(weekRange[0]) + mode + k1 + str(k2) + ".pickle")
                    towrite.to_csv(all_csv, header=True, index=False)
                    for w in weekRange[1:]:
                        towrite = pd.read_pickle('tmp/' + str(w) + mode + k1 + str(k2) + ".pickle")
                        towrite.to_csv(all_csv, header=False, index=False)
    print(f"Step 4 - Extract to CSV - done. ({(time.time()-st)/60:.2f} min)")
    print("완료 → ExtractedData/ 폴더 확인")
