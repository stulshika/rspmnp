from django.test import TestCase


   import datetime
            pk=request.GET.get('pk')
            print(pk)
            a=MEM_PRSLN_DRAFT.objects.get(MAVPRSLNO=str(pk))
            print("aaaaaaaaaaaaaa",a)
            x = MEM_PRSLN.objects.values('MAVPRSLNO').last()
            if x== None:
                y=1
            else:  
                y = int(x['MAVPRSLNO'])+1
            print(y)  
            r=MEM_PRSLN.objects.create(MAVUSERID=a.MAVUSERID,MAVCRTRC=a.MAVCRTRC,MAVPRSLTYPE=a.MAVPRSLTYPE,MAIFINYEAR=a.MAIFINYEAR,MAVPRSLNO=str(y),MAVADDNRPLC=a.MAVADDNRPLC,MAVINDG=a.MAVINDG,MAVCFMW=a.MAVCFMW,MADVRSNDATETIME=datetime.datetime.now(),MAVDEPTCODE=a.MAVDEPTCODE,MAVRLYCODE=a.MAVRLYCODE,MAVDIVCODE=a.MAVDIVCODE,MAVALCNCODE_id=a.MAVALCNCODE_id,MAVPRCHFROM=a.MAVPRCHFROM,MAVDESC=a.MAVDESC,MAVSHRTDESC=a.MAVSHRTDESC,MANBASCCOST=a.MANBASCCOST,MANQTY=a.MANQTY,MANTTLCOST=a.MANTTLCOST,MAVLOCN=a.MAVLOCN,MAVCNSN=a.MAVCNSN,MAVGMSANC=a.MAVGMSANC,MAVCATCODE=a.MAVCATCODE, status_flag1=4)
            b=list(MED_PRSLJSTN_DRAFT.objects.filter(MAVPRSLNO=pk,DLTFLAG=False).values())
            print(r,b)
            for j in b:
                print(j)
                MED_PRSLJSTN.objects.create(MAVPRSLNO=str(y),MATJSFN=j['MATJSFN'])
            print("OK")
            c = list(MED_PRSLUPLDFILE_DRAFT.objects.filter(MAVPRSLNO=pk,DLTFLAG=False).values())
            print(c)
            for j in c:
                MED_PRSLUPLDFILE.objects.create(MAVPRSLNO=str(y),MAVPDFNAME=j['MAVPDFNAME'],MAVORGPDFNAME=j['MAVORGPDFNAME'],MADUPLDDATETIME=j['MADUPLDDATETIME'])
            d=MED_PRSLRPLCDTLS_DRAFT.objects.get(MAVPRSLNO=pk)
            MED_PRSLRPLCDTLS.objects.create(MAVPRSLNO=str(y),MANSIFTNO=d.MANSIFTNO,MAVJOBLOAD=d.MAVJOBLOAD,MAVWORKLOAD=d.MAVWORKLOAD,MAVTOTLSMLRMACN=d.MAVTOTLSMLRMACN,MAVCAPSHRTFALL=d.MAVCAPSHRTFALL,MAVBREKDWNFRQN=d.MAVBREKDWNFRQN,MAVBREKDWNVLUE=d.MAVBREKDWNVLUE,MAVACCRRQRM=d.MAVACCRRQRM,MAACTLCAPB=d.MAACTLCAPB)
            print(c,a.MAVADDNRPLC)
            med_prop_trans.objects.create(MAVPRSLN=r,fro=a.MAVUSERID,to=a.MAVUSERID,action='Initiated',tdate=datetime.datetime.now(),stateflag='0',remarks="Proposal Initiated")
            if a.MAVADDNRPLC == 'R':
                print("welcome r-------------------")
                e=MED_ASSTRGNN_DRAFT.objects.get(MAVPRSLNO=pk)
                MED_ASSTRGNN.objects.create(MAVPRSLNO=str(y),MAVASSTCODE=e.MAVASSTCODE,MAIYEARPURC=e.MAIYEARPURC,MAVITEMCODE=e.MAVITEMCODE,MAVDESC=e.MAVDESC,MAICOST=e.MAICOST,MAIEXPLIFE=e.MAIEXPLIFE)
                MED_ASSTRGNN_DRAFT.objects.filter(MAVPRSLNO=pk).delete()
            elif a.MAVADDNRPLC == 'A':
                f=MED_PRSLRORN_DRAFT.objects.get(MAVPRSLNO=pk)
                MED_PRSLRORN.objects.create(MAVPRSLNO=f.MAVPRSLNO,MARRORPER=f.MARRORPER,MATRORDETL=f.MATRORDETL)
                MED_PRSLRORN_DRAFT.objects.filter(MAVPRSLNO=pk).delete()
            print(y,"----------------")
            
            MEM_PRSLN_DRAFT.objects.filter(MAVPRSLNO=str(pk)).delete()
            MED_PRSLJSTN_DRAFT.objects.filter(MAVPRSLNO=pk,DLTFLAG=False).delete()
            MED_PRSLUPLDFILE_DRAFT.objects.filter(MAVPRSLNO=pk,DLTFLAG=False).delete()
            
           