from coordinate_system import index,coordinate,transfer
from tensor_codec import SHAPES
def exhaustive():
    count=0
    for i in range(10536):
        for a in SHAPES:
            x=coordinate(a,i)
            assert index(a,x)==i
            for b in SHAPES:
                y=transfer(a,b,x)
                assert transfer(b,a,y)==x
                for c in SHAPES:
                    assert transfer(b,c,y)==transfer(a,c,x)
                    count+=1
    return count
