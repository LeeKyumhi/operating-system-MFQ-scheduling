# operating-system MFQ 스케줄링 기법을 
operating system lecture assignment

3개의 RQ를 갖는 MFQ 스케줄링 기법 구현

• Q0: Time quantum 2인RR 스케줄링기법사용

• Q1: Time quantum 4인RR 스케줄링기법사용

• Q2: SPN 스케줄링기법사용


설계 구현 설명:
해당 코드파일은 MFQ 스케줄링 기법을 jupyter notebook 컴파일러를 통해 파이썬으로 구현한 코드입니다. 객체지향 언어인 파이썬을 사용했기에 반복문인 for 문과 while 문이 중첩으로 많이 쓰게 되었습니다. 그렇기에 코드가 굉장히 복잡하고 난해할 것입니다. 그럼에도 각 파트를 나눠서 설명해보도록 하겠습니다. 
 ![image](https://user-images.githubusercontent.com/117491982/222343373-6bed19cc-2e2a-4603-bbe9-9f5c178f1469.png)

첫 부분은 파일에서 프로세스에 관한 데이터를 가져와서 이중 중첩 리스트에 넣어주는 단계입니다. 파일에서 데이터를 한 line씩 읽어오되 라인의 모든 숫자들을 스페이스를 기준으로 나눠서 리스트에 가져와줍니다. txt파일의 첫 번째 line은 프로세스 개수를 나타내기에 pop()으로 없애 주고 해당 번호를 프로세스 개수를 식별하며 루프를 돌리기 위한 process_n으로 저장해줍니다. 
15번째 줄부터는 번호를 제외한 나머지 데이터를 int 값으로 전환하기 위해서 새로운 이중 리스트를 만들어 줍니다. 

![image](https://user-images.githubusercontent.com/117491982/222343543-388eca23-af7a-4b69-9038-20bb55d1c1bf.png)

위 두 함수는 해당 큐에 들어갔을 때 호출되는 함수입니다. X에 입력되는 값은 남은 burst time입니다. 함수에서 Tt와 x를 반환하는데 Tt는 AR를 포함한 Total Turnaround Time을 구하기 위해서 반환하고 x는 그 Tt를 제외한 남은 burst time을 반환합니다. 

 ![image](https://user-images.githubusercontent.com/117491982/222343565-7bb77ee0-5a35-4fcb-a689-9ac78b3f4ca5.png)

앞서 말한 것처럼 이 알고리즘에서는 각 프로세스의 정보를 이중 중첩 리스트로 저장합니다. 
[1, 0, 7] 첫 번째 프로세스 같은 경우에는 이처럼 1은 프로세스 번수, 0은 AT 7은 BT으로 저장되었습니다. 위에 코드에서는 이 리스트 안에 추가로 3개 인덱스를 더 생성해줍니다. 
리스트의 3번째 인덱스는 BT을 복사 붙여주되 이후 코드에서 남은 BT를 저장하는 인덱스로 사용합니다. 
리스트의 4번째 인덱스는 마지막에 TT를 구하기 위해서 AT을 포함한 TT+AT를 저장합니다. (이유는 다른 프로세스가 돌아갈 때도 해당 프로세스가 돌아간 BT까지 더해주면 자신의 프로세스가 끝날 때 AT만 빼주면 자신의 TT를 계산할 수 있습니다. 
리스트의 5번째 인덱스는 해당 프로세스가 들어가야할 큐를 저장합니다. 예를들어 프로세스 1이 큐0에서 자신의 time quantum을 다 사용하고 다음 큐로 들어가야 하면 인덱스 5번을 1로 만들어서 다음에는 큐1로 들어가게끔 합니다.
마지막 rbs_list(remain burst tile list)는 프로세스들의 남은 burst time을 리스트로 만들어주는 것입니다. 
메인 루프를 벗어나게 하기 위해서 존재합니다. 만일 이 리스트에 있는 모든 burst time이 0이되면 알고리즘을 끝냅니다.
 
 ![image](https://user-images.githubusercontent.com/117491982/222343587-d20f53f8-747f-4521-b45f-bf7f361bb07b.png)

55번은 앞서 말했던 거처럼 rbt_list 안에 아직 0이 아닌 값이 있는 찾기 위한 코드입니다. list중에 max값이 0이 되면 모두 0인 것을 뜻하기 때문입니다.
56번 for문은 루프를 돌 때마다 rbt_list의 값들 갱신해주는 코드입니다.
59번 for문 부터는 본격적으로 각 프로세스를 번갈아 가면서 돌려주는 코드입니다. i값에 들어오는 번호에 해당되는 프로세스에 대해서 시작합니다. i번째 프로세스 3번째 인덱스인 남은 burst time을 re_btime으로 넣어줍니다. 만일이 이 변수가 0 이되면 continue로 다음 프로세스로 넘겨줍니다. 
다시 루프가 돌아왔을 때에도 if문에 걸려 스킵하게 됩니다. 
64번 elif문은 해당 프로세스의 5번째 인덱스가 0번큐인지 확인하는 코드입니다. 만일 맞으면 이하의 코드가 실행되고 아니면 다음 큐에서 알아보게 됩니다. 
앞서 말한 해당 함수에 들어가 TT과 re_btime을 반환해줍니다. 
69번은 앞에 인덱스 번호들의 의미를 설명하면서 말했던: burst time이 남은 모든 프로세스에게 인덱스 4번에 TT를 더해주게 됩니다. 
74번: 새로 반환된 남은 burst time을 새로 인덱스 3에 저장해주고 인덱스 5번인 큐를 1로 바꿔줍니다.
77부터79는 나중에 gantt chart 즉 프로세스 스케줄을 출력하기 위해 각 단계를 딕셔너리로 저장해줍니다.

![image](https://user-images.githubusercontent.com/117491982/222343605-8a2a7a58-82c0-4ac7-b9f4-d7938883ccbb.png)

82번부터 95는 두 번째 큐에 대한 내용으로 time quantum 4를 빼는 함수를 호출해주는 거 빼고는 위와 같습니다.
 
![image](https://user-images.githubusercontent.com/117491982/222343623-66d5b004-19b9-4bc7-895e-a1dc9889f779.png)

위 코드는 SPN큐를 구현한 코드입니다. 원리는 모든 프로세스들의 남은 burst time을 한 리스트에 넣어주고 0의 값들을 다 삭제해주고 남은 burst time중에서 min()함수로 최솟값을 구해줍니다. 그리고 그 최솟값이 원래 burst time list 중에 해당되는 index()를 구해주고 그 인덱스에 해당되는 프로세스를 찾아줍니다. 그리고 그 남은 burst time이 즉 실행하게 될 burst time이 되고 프로세스를 끝마치게 됩니다. 

![image](https://user-images.githubusercontent.com/117491982/222343644-8bbe0555-74f0-4765-b988-52b5705c8d18.png)

125는 앞서 구한 총 TT에서 AT을 빼주어 TT을 구하고 인덱스 3에 저장해주는 코드입니다.
126은 최종 TT-burst time을 해서 WT을 구해주는 코드입니다.

실행결과:
gantt 차트를 보면 각 DICT의 KEY값 왼쪽은 프로세스 번수를 나타내고 KEY의 오른쪽은 총 실행 번수입니다. VALUE값은 TT입니다. 나머지는 직관적으로 보시는 바와 같습니다. 
Sample 1
 
![image](https://user-images.githubusercontent.com/117491982/222343661-1573ecd2-1e5e-4cae-bae0-1811ba107836.png)

Sample 2:

![image](https://user-images.githubusercontent.com/117491982/222343711-89cca98d-837b-44d1-bb47-9749052a8cb9.png)

Sample3:

![image](https://user-images.githubusercontent.com/117491982/222343704-ac86bd36-f6eb-4610-84fb-192d61180a09.png)

Sample4:

![image](https://user-images.githubusercontent.com/117491982/222343736-a9f81ae3-512b-4acf-88ae-bc77e171a271.png)
