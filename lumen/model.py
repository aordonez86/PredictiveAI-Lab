import heapq,random
from dataclasses import dataclass

@dataclass(frozen=True)
class Student:
    code:str; group:str; urgency:int; submitted:int; preferences:tuple

def generate(seed,n=100,sessions=20):
    rng=random.Random(seed);students=[]
    for index in range(n):
        group="B" if rng.random()<.38 else "A";choices=rng.sample(range(sessions),rng.randint(2,4) if group=="B" else rng.randint(3,5))
        students.append(Student(f"S{index+1:03}",group,rng.randint(1,5),rng.randrange(500),tuple(choices)))
    capacities=[rng.randint(3,6) for _ in range(sessions)]
    return students,capacities

class Flow:
    def __init__(self,n):self.graph=[[] for _ in range(n)]
    def edge(self,u,v,capacity,cost,tag=None):
        self.graph[u].append([v,capacity,cost,len(self.graph[v]),tag]);self.graph[v].append([u,0,-cost,len(self.graph[u])-1,None])
    def solve(self,source,sink):
        total=0
        while True:
            distance=[10**18]*len(self.graph);previous=[None]*len(self.graph);distance[source]=0;queue=[(0,source)]
            while queue:
                dist,node=heapq.heappop(queue)
                if dist!=distance[node]:continue
                for index,edge in enumerate(self.graph[node]):
                    target,capacity,cost,_,_=edge
                    if capacity and dist+cost<distance[target]:distance[target]=dist+cost;previous[target]=(node,index);heapq.heappush(queue,(distance[target],target))
            if previous[sink] is None or distance[sink]>=0:break
            node=sink
            while node!=source:
                parent,index=previous[node];edge=self.graph[parent][index];edge[1]-=1;self.graph[node][edge[3]][1]+=1;node=parent
            total+=distance[sink]
        return -total

def optimize(students,capacities,bonus=0):
    count,len_sessions=len(students),len(capacities);source=0;student_start=1;session_start=student_start+count;sink=session_start+len_sessions;flow=Flow(sink+1)
    for index,student in enumerate(students):
        flow.edge(source,student_start+index,1,0)
        for rank,session in enumerate(student.preferences):
            utility=10000+student.urgency*100+(len(student.preferences)-rank)*10+(bonus if student.group=="B" else 0)
            flow.edge(student_start+index,session_start+session,1,-utility,(index,session,rank,utility))
    for session,capacity in enumerate(capacities):flow.edge(session_start+session,sink,capacity,0)
    score=flow.solve(source,sink);assigned=[]
    for index in range(count):
        for edge in flow.graph[student_start+index]:
            if edge[4] and edge[1]==0:assigned.append(edge[4])
    return assigned,score

def greedy(students,capacities,order):
    free=list(capacities);assigned=[]
    for index in order:
        student=students[index]
        for rank,session in enumerate(student.preferences):
            if free[session]:free[session]-=1;assigned.append((index,session,rank,0));break
    return assigned

def metrics(students,assignments):
    selected={index:(session,rank) for index,session,rank,_ in assignments};rates={}
    for group in ("A","B"):
        members=[i for i,s in enumerate(students) if s.group==group];rates[group]=sum(i in selected for i in members)/len(members)
    chosen=[students[i] for i in selected]
    return {"coverage":len(selected)/len(students),"mean_urgency":sum(s.urgency for s in chosen)/len(chosen),"mean_rank":sum(rank for _,rank in selected.values())/len(selected),"group_gap":abs(rates["A"]-rates["B"]),"rates":rates}

def fairness_policy(students,capacities):
    candidates=[]
    for bonus in range(0,501,50):
        assignments,score=optimize(students,capacities,bonus);report=metrics(students,assignments);candidates.append((assignments,score,bonus,report))
    return min(candidates,key=lambda row:(-len(row[0]),row[3]["group_gap"],-row[1],row[2]))

def validate(students,capacities,assignments):
    people=set();used=[0]*len(capacities)
    for index,session,rank,_ in assignments:
        assert index not in people and students[index].preferences[rank]==session;people.add(index);used[session]+=1
    assert all(use<=capacity for use,capacity in zip(used,capacities))
