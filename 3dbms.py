##Matrix Formatting
def uiFormat(inputSeq):
    matrix=[]
    for col in inputSeq.split(" "):
        wSplit=col.split(",,") #split the current looked at column into its plane counterparts
        curColDict={}
        for wSepColPos in range(len(wSplit)):
            for n in range(len(wSplit[wSepColPos].split(","))): #wSplit[wSepColPos] being the plane after a limit row
                key=tuple([1]*wSepColPos + [0]*n)
                curColDict[key]=int(wSplit[wSepColPos].split(",")[n])
        matrix.append(curColDict)
    return matrix

def rFormat(raw):
    finalStr = ""
    if type(raw) == dict:
        raw=[raw]
    for colPos in range(len(raw)):
        colParts = ""
        for aw in raw[colPos]:
            if aw == ():
                sep=""
            elif aw[-1] == 1:
                sep=",,"
            else:
                sep=","
            colParts=colParts+sep+str(raw[colPos][aw])
        curCol = "(" + colParts + ")"
        finalStr=finalStr+curCol
    return finalStr
##Matrix Formatting
##Matrix Information
def getElement(MorD,rowAw,colPos=-1): #dynamic for matrices or dictionaries (columns)
    if type(MorD) == dict:
        return MorD.get(tuple(rowAw), 0)
    else:
        colPos=colPos % len(MorD)
        return MorD[colPos].get(tuple(rowAw), 0)

def getRow(matrix,rowAw):
    return [matrix[d].get(tuple(rowAw), 0) for d in range(len(matrix))]

def getDimRow(matrix,aw,dim):
    aw=list(aw)
    nD=[]
    for n in range(len(matrix)):
        nD.append({key: getCol(matrix,n)[key] for key in getCol(matrix,n) if tuple(aw)<=key<tuple(aw+[dim-1])})
    return nD

def getCol(matrix,colPos):
    return matrix[colPos]

def getPlaneInfo(M,planeAw,brPos,ccPos):
    plane=getDimRow(M,planeAw,2)
    pcc=getCol(plane,ccPos)
    pbr=getCol(plane,brPos)
    pbp=plane[brPos:ccPos]
    rD=len(pcc)-len(pbr)
    if brPos == 0:
        rD=rD+1
    pLnzRow=max({aw for aw in pcc})
    orangeAw=planeAw+tuple([0]*(len(pbr)-1))
    if brPos != 0:
        orangeAw=orangeAw+(0,)
    SPAwSet=sorted(list({aw for col in plane for aw in col})) #does not guarantee full row coverage (row delta amount of purple rows)
    validAw=sorted(list(set(SPAwSet+[orangeAw+(0,)*(d+1) for d in range(rD)]))) #valid rows include row delta amount of rows after the orange row
    fullAw=sorted(list({key for col in pbp for key in col}))
    return plane,pcc,pbr,pbp,rD,orangeAw,SPAwSet,pLnzRow,validAw,fullAw
##Matrix Information
##Engine
def ancestorF(matrix,colPos,aw): #aw for aw-ancestors, eg (0,0,0) would be 3-ancestors 
    #this logic was made before plane information gatherer (fat chance I'm changing it)
    PplaneStart=tuple([n for n in list(aw) if n>0])[:-1]
    childPos=colPos % len(matrix)
    childCol=getCol(matrix,childPos)
    ft=list(childCol.keys())
    tuples=sorted([ft[n] for n in range(len(childCol)) if tuple(ft[n])<=aw and tuple(ft[n])>=PplaneStart])
    if getElement(matrix,aw,childPos) == 0:
        return [childPos]
    else:
        cMat=matrix[:childPos+1]
        validPos=[n for n in range(len(cMat))]
        for t in tuples:
            if aw and aw[-1] > 0:
                validPos=LancestorF(matrix,colPos,aw)
            else:
                curRow=[getElement(cMat,t,n) if n in validPos else float('inf') for n in range(len(cMat))]
                curPos=childPos-1
                curAnPos=[childPos]
                curAn=[curRow[-1]]
                while curPos>=0:
                    if curAn[-1]>curRow[curPos]:
                        curAn.append(curRow[curPos])
                        curAnPos.append(curPos)
                    curPos -= 1
                validPos=sorted(curAnPos)
        return validPos

def LancestorF(matrix,colPos,aw):
    childPos=colPos % len(matrix)
    child=getCol(matrix,childPos)
    cMat=matrix[:childPos+1]
    PplaneStart=tuple(list(aw)[:-1]) #??? no clue
    PplaneRowLNZ=max({key for key in child if PplaneStart<=key<aw})
    potAn=ancestorF(cMat,childPos,PplaneRowLNZ) #only (2,) max for now
    An=[getElement(cMat,aw,childPos)]
    AnPos=[childPos]
    limRow=getRow(cMat,aw)
    if getElement(matrix,aw,childPos) == 0:
        return [childPos]
    else:
        for key in getDimRow(cMat,PplaneStart,2)[childPos]:
            for pos in reversed(sorted(potAn)):
                if limRow[pos]<An[-1]:
                    An.append(limRow[pos])
                    AnPos.append(pos)
                    if An[-1] == 0:
                        return sorted(AnPos)
            PplaneRowLNZ=tuple(list(PplaneRowLNZ)[:-1])
            potAn=ancestorF(cMat,potAn[0],PplaneRowLNZ)

def getBRPos(matrix,ccPos,lnzRow):
    brPos=ancestorF(matrix,ccPos,lnzRow)[:-1][-1]
    return brPos

def initialDeltaCol(M,planeAw,brPos,ccPos):
    plane,pcc,pbr,pbp,rD,orangeAw,SPAwSet,pLnzRow,validAw,fullAw=getPlaneInfo(M,planeAw,brPos,ccPos)
    dCol={}
    for aw in validAw:
        if aw < orangeAw:
            dCol[aw]=getElement(plane,aw,ccPos)-getElement(plane,aw,brPos)
        elif aw == orangeAw:
            dCol[aw]=getElement(plane,aw,ccPos)
        elif orangeAw < aw <= orangeAw+tuple([0]*rD):
            dCol[aw]=getElement(plane,aw,ccPos)
    return dCol

def expand(M):
    ccPos=len(M)-1
    awSet=sorted(list({aw for aw in M[ccPos]})) #cut child rows
    plAwSet=sorted(list({aw for aw in awSet if not aw or list(aw)[-1] != 0})) #cut child planes 
    lnzPlane=max(set(plAwSet))
    brPos=getBRPos(M,ccPos,max(set(awSet)))
    dColSet={plaw: initialDeltaCol(M,plaw,brPos,ccPos) for plaw in plAwSet if plaw<lnzPlane}
    origdColSet={k: v.copy() for k,v in dColSet.items()}
    bp=M[brPos:ccPos]
    bp_current=bp.copy() #modifyable and unmodifyable bad parts
    LoAwSet={}
    cm=0 #global multiplier

    while True:
        bp_next=[{} for _ in range(len(bp_current))] #start with an empty case
        cm=cm+1

        for planeAw in plAwSet:
            plane,pcc,pbr,pbp,rD,orangeAw,SPAwSet,pLnzRow,validAw,fullAw=getPlaneInfo(M,planeAw,brPos,ccPos)
            # Finite engine
            if planeAw == lnzPlane:
                delta={}
                for aw in pcc:
                    if aw<pLnzRow:
                        delta[aw]=getElement(plane,aw,ccPos)-getElement(plane,aw,brPos)
                for colPos,col in enumerate(bp_next):
                    curCol=bp_current[colPos].copy()
                    curCol.update(bp_next[colPos])
                    for aw in SPAwSet:
                        element=getElement(bp_current[colPos],aw)
                        if aw<pLnzRow and brPos in ancestorF(M,colPos+brPos,aw):
                            curCol[aw]=int(element+delta[aw])

                    col.update(curCol)
            #Finite Engine
            #Higher Plane Engine
            elif planeAw<lnzPlane:
                dCol=dColSet[planeAw]
                origdCol=origdColSet[planeAw]
                oDelta=origdCol.get(orangeAw,0)
                if planeAw not in LoAwSet:
                    LoAwSet[planeAw]=orangeAw
                LoAw=LoAwSet[planeAw]
                pRows=[{aw: getElement(col,aw) for aw in fullAw if aw>orangeAw} for col in pbp]
                for colPos,col in enumerate(bp_next):
                    curCol=bp_current[colPos].copy()
                    curCol.update(bp_next[colPos])
                    asc=True
                    for aw in origdCol:
                        if aw <= orangeAw:
                            if brPos not in ancestorF(M,brPos+colPos,aw):
                                asc=False
                    for aw in dCol:
                        element=getElement(bp_current[colPos],aw)
                        oElement=getElement(bp[colPos],orangeAw)
                        if asc == True:
                            curCol[aw]=(element+dCol[aw]) if aw<=LoAw else (oElement+dCol[aw])
                        else:
                            if brPos in ancestorF(M,colPos+brPos,aw):
                                curCol[aw]=element+origdCol[aw]
                            else:
                                curCol[aw]=element
                    for aw in pRows[colPos]:
                        if aw+((0,)*rD*cm)>LoAw and asc == True:
                            curCol[aw+((0,)*rD*cm)]=getElement(pRows,aw,colPos)
                    curCol={k: v for k,v in curCol.items() if v != 0}
                    col.update(curCol)
                shifted={(aw+((0,)*rD) if aw>=orangeAw else aw): val for aw,val in dColSet[planeAw].items()}
                dColMaxLen=max(len(k) for k in shifted.keys())
                if len(planeAw) > 0:
                    dColMaxLen=dColMaxLen-len(planeAw)
                allKeys=[planeAw]+[planeAw+(0,)*i for i in range(1,dColMaxLen+1)]
                filled={k: shifted.get(k,oDelta) for k in allKeys}
                dColSet[planeAw].update(filled)
                LoAwSet[planeAw]=LoAw+tuple([0]*rD)
            #Higher Plane Engine
        bp_next=[dict(sorted(d.items())) for d in bp_next]
        yield bp_next
        bp_current = bp_next

def take(M,tLength):
    ccPos=len(M)-1
    expansion=M[:ccPos]
    gen=expand(M)
    for _ in range(1,tLength):
        expansion.extend(next(gen))
    return expansion
##Engine
##Core Variables 
seq=input("Matrix: ")
tLength=int(input("[n]: "))
M=uiFormat(seq)
awSet=sorted(list({aw for aw in M[len(M)-1]}))
brPos=getBRPos(M,len(M)-1,max(set(awSet)))
##Core Variables
##Output
#print(f"Expansion is {take(M,tLength)}") #use this if you want to look at dictionary hell
print(f"\nM = {rFormat(M)}\n")
print(f"Bad root is {rFormat(M[brPos])} @ {brPos}\n")
print(f"M[{tLength}]: {rFormat(take(M,tLength))}")
##Output
