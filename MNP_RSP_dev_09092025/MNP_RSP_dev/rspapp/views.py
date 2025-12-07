from django.shortcuts import render,reverse
# from .models import MEM_PRSLN
from mnpapp.models import *
from mnpapp import models
from rspapp import models as rm
import json
from rest_framework.authtoken import views as authviews
from django.db import connection
from django.core.files.storage import FileSystemStorage
from django.shortcuts import render,redirect,HttpResponseRedirect
from django.http import  JsonResponse,HttpResponse
#prity
from django.contrib import messages 
from django.contrib.auth import authenticate, logout,login, update_session_auth_hash
from django.contrib.auth.hashers import make_password
from django.contrib.auth import get_user_model
user = get_user_model() 
user = MEM_usersn
from django.contrib.sessions.models import Session
import datetime

from mnpapp.views import *



from mnpapp.utils import render_to_pdf
from io import BytesIO
from django.template.loader import get_template
from xhtml2pdf import pisa
from random import randint
import os
import base64 
from datetime import timedelta
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad,unpad
global ekey
BLOCK_SIZE = 32


def rspproposal(request):
    cuser=request.session['username']   
    a=railwayLocationMaster.objects.get(rly_unit_code=request.session['rly'])
    rly = a.location_code
    context={}
    division , user_railway = find_div_railway(request.user.MAV_rlycode_id)
    b = MEM_DEPTMSTN.objects.get(MACDEPTCODE=request.session['department'])
    dept=b.MAVDEPTNAME

    ### M&P PROPOASL type id = 1
    type_id = 2
    permission = list(workflow_user_power.objects.filter(user_flag = type_id, for_user = request.user.MAV_userid).values())
    if len(permission) == 0:
        user_lvl = request.user.MAV_userlvlcode.MAV_userlvlcode
        permission = list(MED_userlvls.objects.filter(delete_flag = False, MAV_userlvlcode = user_lvl).values())

    if request.method == "GET" and request.is_ajax():
        op=request.GET.get('op')
        if op == "fetchcofmowdata":
            val=request.GET.get('val')
            data=list(MEM_ITEMDTLN.objects.filter(MAV_ITEMDETWDE__icontains=val).values('MAV_ITEMDETWDE','MAV_ITEMDESC','MAV_MDESC1','MAV_CPCT1','MAV_CPCT2','MAD_COST2324','MAV_SPFNNO2324'))
            return JsonResponse(data,safe=False)       
        elif op == "fetchirepsdata":
            val=request.GET.get('val')
            data=list(MEM_PRCHORDR.objects.filter(Q(MAV_PRCHORDRNUM__contains=val)|Q(MAV_DESC__contains=val)).values('MAV_PRCHORDRNUM','MAT_PRCHORDRDATE','MAF_RATE','MAV_DESC','MAV_UNIT','MAF_PRCHORDRQTY','MAV_RLY','MAV_PRCHORDRSR').order_by('-MAT_PRCHORDRDATE')[:300])
            for i in range(len(data)):
                data[i]['MAT_PRCHORDRDATE']=data[i]['MAT_PRCHORDRDATE'].strftime('%d-%m-%Y')
            return JsonResponse(data,safe=False)
        elif op=="takedata":
            prslno=request.GET.get('prslno')
            attach=list(rm.med_rspproposal_attachments.objects.filter(prslno=prslno).values())
            data=list(rm.mem_rspproposal.objects.filter(prslno=prslno).values())
            dept=MEM_DEPTMSTN.objects.get(MACDEPTCODE=data[0]['department_id'])
            rly=MED_rlymstr.objects.get(MAV_rlycode=data[0]['rly_id'])
            trans=list(rm.med_rspproposal_trans.objects.filter(prslno=prslno).values().order_by('tid'))
            import datetime
            for i in trans:            
                i['tdate'] = i['tdate'].strftime('%d-%m-%Y %H:%M:%S')                
            data[0]['rly']=rly.MAV_shrtraildesc
            data[0]['department']=dept.MAVDEPTNAME
            data[0].update({'attach':attach})
            data[0].update({'trans':trans})
            print(data)
            return JsonResponse(data, safe = False)
        elif op == "DeleteDraft":
            prsln=request.GET.get('prsln')
            try:
                rm.mem_rspproposal.objects.filter(prslno=prsln).delete()
                rm.med_rspproposal_attachments.objects.filter(prslno = prsln).delete()
                return JsonResponse('Deleted Successfully.',safe=False)  
            except:     
                return JsonResponse('Something went wrong',safe=False)  
    elif request.method == "POST" and request.is_ajax():
        op= request.POST.get('op')
        if op=="savepdf":
            pk= request.POST.get('pk')
            type= request.POST.get('type')
            myfile=request.FILES.get('file11',False)
            title=request.POST.get('title')
            supdoc = request.FILES['file11']
            folder='media/images'
            fs=FileSystemStorage(location=folder)
            files=fs.save(supdoc.name,supdoc)
            upload_pdf=fs.url(files)
            upload_pdf=str(upload_pdf).split('media/')
            upload_pdf='images/'+upload_pdf[1]
            import datetime
            print(pk,title,supdoc,folder,fs,files,upload_pdf)
            if type=='D':
                pdf_record = MED_PRSLUPLDFILE_DRAFT.objects.create(MAVPRSLNO=pk,MAVPDFNAME=title,MAVORGPDFNAME=upload_pdf,MADUPLDDATETIME=datetime.datetime.now())
            data = list(MED_PRSLUPLDFILE_DRAFT.objects.filter(MAVPRSLNO=pk,DLTFLAG=False).values())
            return JsonResponse({'success': 'Data saved successfully','data':data})
        
    elif request.method == "POST":
        submit=request.POST.get('submit')
        if submit=="Save Proposal":
            finyr=request.POST.get('finance_year')
            rep=request.POST.get('rep')
            rstype=request.POST.get('rstype')
            alloc=request.POST.get('alloc')
            department=request.POST.get('depart')
            division=request.POST.get('division')
            railway=request.user.MAV_rlycode_id
            category=request.POST.get('category')
            itemdesc=request.POST.get('itemdesc')
            itemqty=request.POST.get('itemqty')
            itemunit=request.POST.get('itemunit')
            outstanding=request.POST.get('outstanding')
            consignee=request.POST.get('consignee')
            location=request.POST.get('location')
            bcost=request.POST.get('bcost')
            gst=request.POST.get('gst')
            enhm=request.POST.get('enhm')
            sports=request.POST.get('sports')
            dng=request.POST.get('dng')
            misccost=request.POST.get('misccost')
            unitcost=request.POST.get('unitcost')
            totalcost=request.POST.get('totalcost')
            outlay=request.POST.get('outlay')
            justification=request.POST.get('justification')
            remarks=request.POST.get('remarks')
            ror=request.POST.get('ror')
            rorrem=request.POST.get('rorrem')
            efcountno=request.POST.get('efcountno')
            countno= efcountno.split(',')
            edit= int(request.POST.get('edit'))
            import datetime
            created_date = datetime.datetime.now()
            created_by_user = request.user.MAV_userid
            dept=MEM_DEPTMSTN.objects.get(MAVDEPTNAME=department)
            tod = datetime.datetime.now()
            if edit==0:
                a=rm.mem_rspproposal.objects.create(created_by_user_id = created_by_user, created_date = created_date, finyr = finyr,requirement = rep,rstype=rstype,
                                                    allocation=alloc,rly_id=railway,division=division,department=dept,category=category,itemdesc=itemdesc,
                                                    itemqty=itemqty,itemunit=itemunit,outstandingbalance=outstanding,totalcost=totalcost,
                                                    outlay= outlay,consignee= consignee,location= location,basiccost= bcost,gst=gst, enhm = enhm, sports = sports,
                                                    dandgcharges=dng,misccharges=misccost,costperunit=unitcost,justification= justification,
                                                    remarks= remarks,ror= ror,rorremarks= rorrem,filewith=cuser,fileinitiatedby=cuser)          
                for i in range(len(countno)):
                    title = "titleupload"+str(countno[i])
                    title = request.POST.get(title)
                    uploadpdf="uploadPDF"+str(countno[i])
                    uploadpdf=request.FILES[uploadpdf]
                    rm.med_rspproposal_attachments.objects.create(prslno = a,title = title,attachments=uploadpdf )
                messages.success(request,'Your Proposal Saved successfully...')
            else:
                rm.mem_rspproposal.objects.filter(prslno=edit).update(finyr = finyr,requirement = rep,rstype=rstype,allocation=alloc,category=category,itemdesc=itemdesc,itemqty=itemqty,itemunit=itemunit,outstandingbalance=outstanding,totalcost=totalcost,outlay= outlay,consignee= consignee,location= location,basiccost= bcost,gst=gst, enhm = enhm, sports = sports,dandgcharges=dng,misccharges=misccost,costperunit=unitcost,justification= justification,remarks= remarks,ror= ror,rorremarks=rorrem,filewith=cuser,fileinitiatedby=cuser)         
                a=rm.mem_rspproposal.objects.get(prslno=edit) 
                for i in range(len(countno)):
                    title="titleupload"+str(countno[i])
                    attachid="attachid"+str(countno[i])
                    attachid=request.POST.get(attachid)
                    title=request.POST.get(title)
                    uploadpdf="uploadPDF"+str(countno[i])
                    
                    if attachid != None and attachid != '': 
                        rm.med_rspproposal_attachments.objects.filter(prslno = a.prslno,title=title).update(flag='N')
                    else:
                        uploadpdf=request.FILES[uploadpdf]                       
                        rm.med_rspproposal_attachments.objects.create(prslno = a,title = title,attachments=uploadpdf,flag='N')
                rm.med_rspproposal_attachments.objects.filter(prslno = a.prslno,flag=None).delete()
                rm.med_rspproposal_attachments.objects.filter(prslno = a.prslno).update(flag =None)
                # rm.med_rspproposal_trans.objects.create(prslno = a,tdate=tod,fro=cuser,to=cuser,action="Edited",remarks="Proposal Edited",stateflag='0')
                messages.success(request,'Your Proposal Edited successfully...')

        elif submit=="Finalize":
            finyr=request.POST.get('finance_year')
            rep=request.POST.get('rep')
            rstype=request.POST.get('rstype')
            alloc=request.POST.get('alloc')
            department=request.POST.get('depart')
            division=request.POST.get('division')
            railway=request.user.MAV_rlycode_id
            category=request.POST.get('category')
            itemdesc=request.POST.get('itemdesc')
            itemqty=request.POST.get('itemqty')
            itemunit=request.POST.get('itemunit')
            outstanding=request.POST.get('outstanding')
            consignee=request.POST.get('consignee')
            location=request.POST.get('location')
            bcost=request.POST.get('bcost')
            gst=request.POST.get('gst')
            enhm=request.POST.get('enhm')
            sports=request.POST.get('sports')
            dng=request.POST.get('dng')
            misccost=request.POST.get('misccost')
            unitcost=request.POST.get('unitcost')
            totalcost=request.POST.get('totalcost')
            outlay=request.POST.get('outlay')
            justification=request.POST.get('justification')
            remarks=request.POST.get('remarks')
            ror=request.POST.get('ror')
            rorrem=request.POST.get('rorrem')
            efcountno=request.POST.get('efcountno')
            countno= efcountno.split(',')
            edit= int(request.POST.get('edit'))
            import datetime
            created_date = datetime.datetime.now()
            created_by_user = request.user.MAV_userid
            dept=MEM_DEPTMSTN.objects.get(MAVDEPTNAME=department)
            tod = datetime.datetime.now()
            if edit==0:
                a=rm.mem_rspproposal.objects.create(created_by_user_id = created_by_user, created_date = created_date, finyr = finyr,requirement = rep,rstype=rstype,
                                                    allocation=alloc,rly_id=railway,division=division,department=dept,category=category,itemdesc=itemdesc,
                                                    itemqty=itemqty,itemunit=itemunit,outstandingbalance=outstanding,totalcost=totalcost,
                                                    outlay= outlay,consignee= consignee,location= location,basiccost= bcost,gst=gst, enhm = enhm, sports = sports,
                                                    dandgcharges=dng,misccharges=misccost,costperunit=unitcost,justification= justification,
                                                    remarks= remarks,ror= ror,rorremarks= rorrem,filewith=cuser,fileinitiatedby=cuser, form_status = 1)          
                for i in range(len(countno)):
                    title = "titleupload"+str(countno[i])
                    title = request.POST.get(title)
                    uploadpdf="uploadPDF"+str(countno[i])
                    uploadpdf=request.FILES[uploadpdf]
                    rm.med_rspproposal_attachments.objects.create(prslno = a,title = title,attachments=uploadpdf )
                messages.success(request,'Your Proposal Finalized successfully...')
            else:
                rm.mem_rspproposal.objects.filter(prslno=edit).update(finyr = finyr,requirement = rep,rstype=rstype,allocation=alloc,category=category,itemdesc=itemdesc,itemqty=itemqty,itemunit=itemunit,outstandingbalance=outstanding,totalcost=totalcost,outlay= outlay,consignee= consignee,location= location,basiccost= bcost,gst=gst, enhm = enhm, sports = sports,dandgcharges=dng,misccharges=misccost,costperunit=unitcost,justification= justification,remarks= remarks,ror= ror,rorremarks=rorrem,filewith=cuser,fileinitiatedby=cuser,  form_status = 1)         
                a=rm.mem_rspproposal.objects.get(prslno=edit)                
                for i in range(len(countno)):
                    title="titleupload"+str(countno[i])
                    attachid="attachid"+str(countno[i])
                    attachid=request.POST.get(attachid)
                    title=request.POST.get(title)
                    uploadpdf="uploadPDF"+str(countno[i])
                    
                    if attachid != None and attachid != '':
                        rm.med_rspproposal_attachments.objects.filter(prslno = a.prslno,title=title).update(flag='N')
                    else:
                        uploadpdf=request.FILES[uploadpdf]                       
                        rm.med_rspproposal_attachments.objects.create(prslno = a,title = title,attachments=uploadpdf,flag='N')
                rm.med_rspproposal_attachments.objects.filter(prslno = a.prslno,flag=None).delete()
                rm.med_rspproposal_attachments.objects.filter(prslno = a.prslno).update(flag =None)
                messages.success(request,'Your Proposal Finalized successfully...')

        elif submit=="Initiate":
            finyr=request.POST.get('finance_year')
            rep=request.POST.get('rep')
            rstype=request.POST.get('rstype')
            alloc=request.POST.get('alloc')
            department=request.POST.get('depart')
            division=request.POST.get('division')
            railway=request.user.MAV_rlycode_id
            category=request.POST.get('category')
            itemdesc=request.POST.get('itemdesc')
            itemqty=request.POST.get('itemqty')
            itemunit=request.POST.get('itemunit')
            outstanding=request.POST.get('outstanding')
            consignee=request.POST.get('consignee')
            location=request.POST.get('location')
            bcost=request.POST.get('bcost')
            gst=request.POST.get('gst')
            enhm=request.POST.get('enhm')
            sports=request.POST.get('sports')
            dng=request.POST.get('dng')
            misccost=request.POST.get('misccost')
            unitcost=request.POST.get('unitcost')
            totalcost=request.POST.get('totalcost')
            outlay=request.POST.get('outlay')
            justification=request.POST.get('justification')
            remarks=request.POST.get('remarks')
            ror=request.POST.get('ror')
            rorrem=request.POST.get('rorrem')
            efcountno=request.POST.get('efcountno')
            countno= efcountno.split(',')
            edit= int(request.POST.get('edit'))
            import datetime
            created_date = datetime.datetime.now()
            created_by_user = request.user.MAV_userid
            dept=MEM_DEPTMSTN.objects.get(MAVDEPTNAME=department)
            tod = datetime.datetime.now()
            if edit==0:
                main=rm.mem_rspproposal.objects.create(created_by_user_id = created_by_user, created_date = created_date, finyr = finyr,requirement = rep,rstype=rstype,
                                                    allocation=alloc,rly_id=railway,division=division,department=dept,category=category,itemdesc=itemdesc,
                                                    itemqty=itemqty,itemunit=itemunit,outstandingbalance=outstanding,totalcost=totalcost,
                                                    outlay= outlay,consignee= consignee,location= location,basiccost= bcost,gst=gst, enhm = enhm, sports = sports,
                                                    dandgcharges=dng,misccharges=misccost,costperunit=unitcost,justification= justification,
                                                    remarks= remarks,ror= ror,rorremarks= rorrem,filewith=cuser,fileinitiatedby=cuser)          
                for i in range(len(countno)):
                    title = "titleupload"+str(countno[i])
                    title = request.POST.get(title)
                    uploadpdf="uploadPDF"+str(countno[i])
                    uploadpdf=request.FILES[uploadpdf]
                    rm.med_rspproposal_attachments.objects.create(prslno = main,title = title,attachments=uploadpdf )
                messages.success(request,'Your Proposal Initiated successfully...')
                edit = main.prslno
            else:
                rm.mem_rspproposal.objects.filter(prslno=edit).update(finyr = finyr,requirement = rep,rstype=rstype,allocation=alloc,category=category,itemdesc=itemdesc,itemqty=itemqty,itemunit=itemunit,outstandingbalance=outstanding,totalcost=totalcost,outlay= outlay,consignee= consignee,location= location,basiccost= bcost,gst=gst, enhm = enhm, sports = sports,dandgcharges=dng,misccharges=misccost,costperunit=unitcost,justification= justification,remarks= remarks,ror= ror,rorremarks=rorrem,filewith=cuser,fileinitiatedby=cuser)         
                a=rm.mem_rspproposal.objects.get(prslno=edit)                
                for i in range(len(countno)):
                    title="titleupload"+str(countno[i])
                    attachid="attachid"+str(countno[i])
                    attachid=request.POST.get(attachid)
                    title=request.POST.get(title)
                    uploadpdf="uploadPDF"+str(countno[i])
                    
                    if attachid != None and attachid != '':
                        rm.med_rspproposal_attachments.objects.filter(prslno = a.prslno,title=title).update(flag='N')
                    else:
                        uploadpdf=request.FILES[uploadpdf]                       
                        rm.med_rspproposal_attachments.objects.create(prslno = a,title = title,attachments=uploadpdf,flag='N')
                rm.med_rspproposal_attachments.objects.filter(prslno = a.prslno,flag=None).delete()
                rm.med_rspproposal_attachments.objects.filter(prslno = a.prslno).update(flag =None)
                messages.success(request,'Your Proposal Initiated successfully...')
            
            main = rm.mem_rspproposal.objects.filter(prslno=edit)
            try:
                a11 = request.user.MAV_rlycode.location_code
                b11 = request.user.MAV_rlycode.location_type
                railway_initiate = a11 +'/'+b11
            except:
                railway_initiate = ' - '
            if main.exists():
                data = main.last()
                id = data.prslno
                description = data.itemdesc 
                if description != None:
                    description = description[:500]
                module = 'RSP'
                status = 'Initiate'
                doc = '/rsp_document_pdf'
                if doc == 'doc' or doc == '':
                    doc = None
                url = '/rspproposal'
                if url == 'url' or url == '':
                    url = None
                msg = ''
                import datetime
                curr_date = datetime.datetime.now()
                ws = list(workflow_status.objects.filter(status_name = status).values('status_id'))
                if len(ws) > 0:
                    status_id = ws[0]['status_id']
                    wt = list(workflow_type.objects.filter(module_name = module).values('type_id'))
                    if len(wt) > 0:
                        type_id = wt[0]['type_id']
                        if workflow_activity_request.objects.filter(mod_id = id,type_id = type_id ).exists():
                            msg = f'Cannot {status}, as this {module} is already present in Workflow.'
                        else:
                            workflow_id = workflow_activity_request.objects.create(type_id_id = type_id,
                                                                    status_id = status_id, 
                                                                    url = url,
                                                                    doc_url = doc,
                                                                    mod_id = id,
                                                                    mod_name = edit,
                                                                    pending_with_id = request.user.MAV_userid,
                                                                    desc = description,
                                                                    railway = railway_initiate)
                            
                            workflow_transaction.objects.create(workflow_id = workflow_id,
                                        by_user_id = request.user.MAV_userid,
                                        status_id = status_id,
                                        date = curr_date,
                                        remarks = 'Initiated By Self'
                                        )
                            
                            msg = f'Successfully {status}, Please go to workflow application for further Action.'
                            return redirect('/workflow_application')
                    else:
                        msg = f'Cannot {status}, as this module is not linked with Workflow. Please contact Admin.'
                    
                else:
                    msg = f'Cannot {status}, as this Status is not linked with Workflow. Please contact Admin.'

        elif submit=="Revise":
            finyr=request.POST.get('finance_year')
            rep=request.POST.get('rep')
            rstype=request.POST.get('rstype')
            alloc=request.POST.get('alloc')
            department=request.POST.get('depart')
            division=request.POST.get('division')
            railway=request.user.MAV_rlycode_id
            category=request.POST.get('category')
            itemdesc=request.POST.get('itemdesc')
            itemqty=request.POST.get('itemqty')
            itemunit=request.POST.get('itemunit')
            outstanding=request.POST.get('outstanding')
            consignee=request.POST.get('consignee')
            location=request.POST.get('location')
            bcost=request.POST.get('bcost')
            gst=request.POST.get('gst')
            enhm=request.POST.get('enhm')
            sports=request.POST.get('sports')
            dng=request.POST.get('dng')
            misccost=request.POST.get('misccost')
            unitcost=request.POST.get('unitcost')
            totalcost=request.POST.get('totalcost')
            outlay=request.POST.get('outlay')
            justification=request.POST.get('justification')
            remarks=request.POST.get('remarks')
            ror=request.POST.get('ror')
            rorrem=request.POST.get('rorrem')
            efcountno=request.POST.get('efcountno')
            countno= efcountno.split(',')
            edit= int(request.POST.get('edit'))
            import datetime
            created_date = datetime.datetime.now()
            created_by_user = request.user.MAV_userid
            dept=MEM_DEPTMSTN.objects.get(MAVDEPTNAME=department)
            tod = datetime.datetime.now()
            # edit = '18'

            user_id = request.user.MAV_userid
            curr_date = datetime.datetime.now()
            prev_data = list(rm.mem_rspproposal.objects.filter(prslno=edit, form_status = 1).values())
            prev_data_attach = list(rm.med_rspproposal_attachments.objects.filter(prslno = edit).values('title','attachments'))

            if len(prev_data):
                prev_data = prev_data[0]
                version = prev_data['version'] - 1 

                if rm.mem_rspproposal_version.objects.filter(prslno = edit, revised_by = user_id, version = version).exists():
                    prev_data['version'] = version
                
                else:
                    version = version + 1
                    rm.mem_rspproposal_version.objects.create(revised_by_id = user_id,version = version, prslno = edit)
                    rm.mem_rspproposal.objects.filter(prslno=edit, form_status = 1).update(version = version + 1)
                    
            
            rm.mem_rspproposal.objects.filter(prslno=edit).update(finyr = finyr,requirement = rep,rstype=rstype,allocation=alloc,
                                                                  category=category,itemdesc=itemdesc,itemqty=itemqty,itemunit=itemunit,
                                                                  outstandingbalance=outstanding,totalcost=totalcost,outlay= outlay,
                                                                  consignee= consignee,location= location,basiccost= bcost,gst=gst, enhm = enhm, sports = sports,
                                                                  dandgcharges=dng,misccharges=misccost,costperunit=unitcost,
                                                                  justification= justification,remarks= remarks,ror= ror,
                                                                  rorremarks=rorrem,filewith=cuser,fileinitiatedby=cuser)         
            a=rm.mem_rspproposal.objects.get(prslno=edit)   
            for i in range(len(countno)):
                title="titleupload"+str(countno[i])
                attachid="attachid"+str(countno[i])
                attachid=request.POST.get(attachid)
                title=request.POST.get(title)
                uploadpdf="uploadPDF"+str(countno[i])
                # attachid = None
                if attachid != None and attachid != '':
                    rm.med_rspproposal_attachments.objects.filter(prslno = a.prslno,title=title).update(flag='N')
                else:
                    uploadpdf=request.FILES[uploadpdf]                       
                    rm.med_rspproposal_attachments.objects.create(prslno = a,title = title,attachments=uploadpdf,flag='N')
            rm.med_rspproposal_attachments.objects.filter(prslno = a.prslno,flag=None).delete()
            rm.med_rspproposal_attachments.objects.filter(prslno = a.prslno).update(flag =None)


            latest_data = list(rm.mem_rspproposal.objects.filter(prslno=edit, form_status = 1).values())
            if len(latest_data):
                latest_data = latest_data[0]
                del latest_data['version']
                del prev_data['version']
                different_values = {key: (prev_data[key], latest_data[key]) 
                            for key in prev_data 
                            if key in latest_data and prev_data[key] != latest_data[key]}
                
                if len(different_values) > 0:
                    different = {}
                    different['byuser'] = f'{request.user.MAV_username}({request.user.MAV_userid})' 
                    different['date'] = f"{curr_date.strftime('%d-%m-%Y %H:%M:%S')}"
                    different['changed_data'] = different_values
                    obj = get_object_or_404(mem_rspproposal_version, prslno = edit, revised_by = user_id, version = version)
                    if isinstance(obj.prsln_data, list):
                        obj.prsln_data.append(different)
                    else:
                        obj.prsln_data = [different]
                    obj.save()


            latest_data_attach = list(rm.med_rspproposal_attachments.objects.filter(prslno = edit).values('title','attachments'))
            dict1 = {item['title']: item for item in prev_data_attach}
            dict2 = {item['title']: item for item in latest_data_attach}
            differences = []
            all_keys = set(dict1.keys()).union(dict2.keys())
            for key in all_keys:
                entry1 = dict1.get(key)
                entry2 = dict2.get(key)
                
                if entry1 and entry2:
                    for k in set(entry1.keys()).union(entry2.keys()):
                        val1 = entry1.get(k)
                        val2 = entry2.get(k)
                        if val1 != val2:
                            differences.append({
                                'field': k,
                                'prev': val1,
                                'present': val2
                            })
                elif entry1:
                    for k in entry1.keys():
                        differences.append({
                            'field': k,
                            'prev': entry1.get(k),
                            'present': None
                        })
                elif entry2:
                    for k in entry2.keys():
                        differences.append({
                            'field': k,
                            'prev': None,
                            'present': entry2.get(k)
                        })
            if len(differences):
                    different = {}
                    different['byuser'] = f'{request.user.MAV_username}({request.user.MAV_userid})' 
                    different['date'] = f"{curr_date.strftime('%d-%m-%Y %H:%M:%S')}"
                    different['changed_data'] = differences
                    obj = get_object_or_404(mem_rspproposal_version, prslno = edit, revised_by = user_id, version = version)
                    if isinstance(obj.prsln_attach_data, list):
                        obj.prsln_attach_data.append(different)
                    else:
                        obj.prsln_attach_data = [different]
                    obj.save()

            messages.success(request,'Your Proposal Revised successfully...')
        
        return redirect('/rspproposal')
            
    elif request.method == "GET":
        submit = request.GET.get('submit')
        if submit == "editcall":
            id=request.GET.get('id')
            data=list(rm.mem_rspproposal.objects.filter(prslno = id).values())
            if len(data) == 0:
                return HttpResponse('You cannot edit the proposal as it does not exist')
            
            if len(data):
                m1 = list(rm.mem_rspproposal.objects.filter(prslno = id, form_status = 1).values())
                if len(m1):
                    return HttpResponse('You cannot edit the proposal as it is Finalized.')
                
            attach = list(rm.med_rspproposal_attachments.objects.filter(prslno=id).values())
            data = list(rm.mem_rspproposal.objects.filter(prslno=id).values())
            division , user_railway = find_div_railway(data[0]['rly_id'])
            b = MEM_DEPTMSTN.objects.get(MACDEPTCODE=data[0]['department_id'])
            dept=b.MAVDEPTNAME
            del data[0]['created_date']
            data[0].update({'attach':attach})
            data[0].update({'railway':user_railway})
            data[0].update({'division':division})
            data[0].update({'department':dept})
            just = data[0]['justification']
            if just != None:
                encrpt = encryption_decription()
                try:
                    just = encrpt.decryptWithAesEinspect(just)
                except:
                    just = just
            else:
                just = ''

            remarks = data[0]['remarks']
            if just != None:
                encrpt = encryption_decription()
                try:
                    remarks = encrpt.decryptWithAesEinspect(remarks)
                except:
                    remarks = remarks
            else:
                remarks = ''
            rorrem = data[0]['rorremarks']
            if rorrem != None:
                encrpt = encryption_decription()
                try:
                    rorrem = encrpt.decryptWithAesEinspect(rorrem)
                except:
                    rorrem = rorrem
            else:
                rorrem = ''
            context.update({'just':just,'remarks':remarks ,'rorrem':rorrem, 'old':'Y', 'id':id, 'edit_type':'D', 'data': json.dumps(data)})
        
        elif submit == "WorkflowEdit":
            id=request.GET.get('id')
            data=list(rm.mem_rspproposal.objects.filter(prslno = id, form_status = 0).values())
            if len(data) == 0:
                return HttpResponse('You are not not eligible to edit the form or proposal does not exist or proposal already finalize')
            
            attach = list(rm.med_rspproposal_attachments.objects.filter(prslno=id).values())
            data = list(rm.mem_rspproposal.objects.filter(prslno=id).values())
            division , user_railway = find_div_railway(data[0]['rly_id'])
            b = MEM_DEPTMSTN.objects.get(MACDEPTCODE=data[0]['department_id'])
            dept=b.MAVDEPTNAME
            del data[0]['created_date']
            data[0].update({'attach':attach})
            data[0].update({'railway':user_railway})
            data[0].update({'division':division})
            data[0].update({'department':dept})
            just = data[0]['justification']
            if just != None:
                encrpt = encryption_decription()
                try:
                    just = encrpt.decryptWithAesEinspect(just)
                except:
                    just = just
            else:
                just = ''

            remarks = data[0]['remarks']
            if just != None:
                encrpt = encryption_decription()
                try:
                    remarks = encrpt.decryptWithAesEinspect(remarks)
                except:
                    remarks = remarks
            else:
                remarks = ''
            rorrem = data[0]['rorremarks']
            if rorrem != None:
                encrpt = encryption_decription()
                try:
                    rorrem = encrpt.decryptWithAesEinspect(rorrem)
                except:
                    rorrem = rorrem
            else:
                rorrem = ''
            context.update({'just':just,'remarks':remarks ,'rorrem':rorrem, 'old':'Y', 'id':id, 'edit_type':'D', 'data': json.dumps(data)})
        

        elif submit == "editprop":
            id=request.GET.get('id')
            data=list(rm.mem_rspproposal.objects.filter(prslno = id, form_status = 1).values())
            if len(data) == 0:
                return HttpResponse('You are not not eligible to Revise the proposal or Proposal number does not exist.')
            else:
                if workflow_transaction.objects.filter(status__in = [2,9] , workflow_id__in = workflow_activity_request.objects.filter(mod_id = id, type_id__in = workflow_type.objects.filter(module_name = 'RSP').values('type_id')).values('workflow_id')).exists():
                    return HttpResponse('Proposal already Sanctioned or Rejected. So, cannot be revised.')

            
            attach = list(rm.med_rspproposal_attachments.objects.filter(prslno=id).values())
            data = list(rm.mem_rspproposal.objects.filter(prslno=id).values())
            division , user_railway = find_div_railway(data[0]['rly_id'])
            b = MEM_DEPTMSTN.objects.get(MACDEPTCODE=data[0]['department_id'])
            dept=b.MAVDEPTNAME
            del data[0]['created_date']
            data[0].update({'attach':attach})
            data[0].update({'railway':user_railway})
            data[0].update({'division':division})
            data[0].update({'department':dept})
            just = data[0]['justification']
            if just != None:
                encrpt = encryption_decription()
                try:
                    just = encrpt.decryptWithAesEinspect(just)
                except:
                    just = just
            else:
                just = ''

            remarks = data[0]['remarks']
            if just != None:
                encrpt = encryption_decription()
                try:
                    remarks = encrpt.decryptWithAesEinspect(remarks)
                except:
                    remarks = remarks
            else:
                remarks = ''
            rorrem = data[0]['rorremarks']
            if rorrem != None:
                encrpt = encryption_decription()
                try:
                    rorrem = encrpt.decryptWithAesEinspect(rorrem)
                except:
                    rorrem = rorrem
            else:
                rorrem = ''
            context.update({'just':just,'remarks':remarks ,'rorrem':rorrem, 'old':'Y', 'id':id, 'edit_type':'R', 'data': json.dumps(data)})
        
        else:
            context.update({'old':'N'})
    
    import datetime
    
    tod=datetime.datetime.today()
    m=tod.strftime('%m')
    if int(m) <= 3:
        styr=(int(tod.strftime('%Y'))-1)
    else:
        styr=(int(tod.strftime('%Y')))
    finyear=[]
    for i in range(3):
        styr=styr+i
        yr=str(styr)+"-"+str(int(str(styr)[-2:])+1).zfill(2)        
        finyear.append(yr)
    z = list(MEM_ITEMMSTN.objects.values_list('MAV_ITEM_CODE', 'MAV_ITEM_NAME'))
    activity_obj = list(MED_ALCNN.objects.values('MAVALCN','MAVALCNCODE'))
    obj=list(MED_CTGY.objects.values('MAVCATNAME','MACCATCODE'))
    obj2=list(MEM_DEPTMSTN.objects.values('MAVDEPTNAME','MACDEPTCODE'))
    rsproposal=list(rm.mem_rspproposal.objects.filter(fileinitiatedby=cuser).values())
    rolling_stock = list(rolling_stock_type.objects.values('rl_name').order_by('rl_name'))
    location=list(railwayLocationMaster.objects.all().values('location_code').distinct('location_code'))
    rs_cat = list(rolling_stock_category.objects.values('cat_name').order_by('cat_name'))
    rs_unit = list(item_unit.objects.values('unit_name').order_by('unit_name'))
    finalize = False
    initiate = False
    draft = True
    revise = False

    id = context.get('id',0)
    if len(permission) > 0:
        finalize = permission[0]['finalize']
        initiate = permission[0]['drafting']
    
    if id != 0:
        if context.get('edit_type',None) == 'R':
            initiate = False
            draft = False
            finalize = False
            revise = True if permission[0]['revise'] else False
        else:
            data = rm.mem_rspproposal.objects.filter(prslno = id)
            if data.exists():
                raw = data.first()
                prsl_no = raw.prslno
                if workflow_activity_request.objects.filter(mod_name = prsl_no, type_id__in = workflow_type.objects.filter(module_name = 'RSP').values('type_id') ).exists():
                    initiate = False
                if (raw).form_status == 1:
                    draft = False
                    finalize = False
                    if len(permission) > 0:
                        revise = permission[0]['revise']
        

    context.update({
        'id':id,
        'finyr':finyear,
        'z':z,       
        'activity_obj':activity_obj,
        'obj': obj,
        'obj2': obj2,
        'location':location,
        'rsproposal':rsproposal,
        'rolling_stock':rolling_stock,
        'rs_cat':rs_cat,
        'rs_unit':rs_unit,
        })
    
    context.update({
        'dept':dept,
        'rly':user_railway,
        'division':division,
        'finalize':finalize,
        'initiate':initiate,
        'draft':draft,
        'revise':revise,
        'rolling_stock':rolling_stock,
        'rs_cat':rs_cat,
        'rs_unit':rs_unit,
    })
    return render(request, 'rspproposal.html',context)
    
def list_of_rsp_proposal(request):
    current_year = datetime.datetime.now().year
    cuser=request.user 
    selected_year = str(current_year) + '-' + str(current_year+1)[2:]
    
     
    descendants = set()
    descendants = fetch_descendants(cuser.MAV_rlycode_id,descendants)
    descendants.add(cuser.MAV_rlycode_id)

    if request.method == 'POST':
        selected_year = request.POST.get('selected_year')

    if not selected_year or request.POST.get('show_all'):
        obj = rm.mem_rspproposal.objects.filter(rly__in = descendants).values('prslno','rly_id__location_code', 'itemdesc','category', 'allocation', 'totalcost', 'fileinitiatedby', 'filewith', 'department_id__MAVDEPTNAME','form_status', 'created_by_user_id__MAV_userdesig','workflow_status','created_date','rly_id')
        
    else:
        obj = rm.mem_rspproposal.objects.filter(finyr = selected_year, rly__in = descendants).values('prslno','rly_id__location_code', 'itemdesc','category', 'allocation', 'totalcost', 'fileinitiatedby', 'filewith', 'department_id__MAVDEPTNAME','form_status','created_by_user_id__MAV_userdesig','workflow_status','created_date','rly_id')
    
    print("3")
    draft_data = []
    finalized_data = []
    vetted = []
    unvetted = []
    rejected = []
    approved = []
    gmpower = []
    sanction = [] 
    print("3.0")
    #all_id = list(obj.values_list('prslno', flat=True))
    all_id = [i['prslno'] for i in obj]
    all_id_current_status = list(workflow_activity_request.objects.filter(mod_id__in = all_id, type_id__in = workflow_type.objects.filter(module_name = 'RSP').values('type_id') ).values('status_id__status_name','pending_with_id__MAV_userdesig','workflow_id','mod_id'))
    workflow_dict = {}


    add_list = list(general_workflow_logic.objects.filter(code = 'View', user_flag = 'RSP').values('not_req_coordinator_id'))
    if len(add_list):
        add_list = add_list[0]['not_req_coordinator_id'].split(',')
    cuser_id = request.user.MAV_userid

    if request.session["userrole"] in add_list:
        transactions = workflow_transaction.objects.filter(workflow_id__in = [i['workflow_id'] for i in all_id_current_status],pull_back = False).values('workflow_id','status','by_user','by_user__MAV_rlycode','to_user','to_user__MAV_rlycode','reply','trans_id','vetted_qty','vetted_cost', 'by_user_id__MAV_userdesig').order_by('-trans_id')
    else:
        transactions = workflow_transaction.objects.filter( workflow_id__in = [i['workflow_id'] for i in all_id_current_status],pull_back = False).values('workflow_id','workflow_id_id__mod_id','status','by_user','by_user__MAV_rlycode','to_user','to_user__MAV_rlycode','reply','trans_id','vetted_qty','vetted_cost', 'by_user_id__MAV_userdesig').order_by('-trans_id')
        all_mod_id = [item['workflow_id_id__mod_id'] for item in transactions]
        selected_year = str(selected_year)
        obj = rm.mem_rspproposal.objects.filter(Q(prslno__in = all_mod_id) | Q(created_by_user = request.user.MAV_userid), finyr = selected_year, rly__in = descendants).values('prslno','rly_id__location_code', 'itemdesc','category', 'allocation', 'totalcost', 'fileinitiatedby', 'filewith', 'department_id__MAVDEPTNAME','form_status','created_by_user_id__MAV_userdesig','workflow_status','created_date','rly_id')

        # obj = MEM_PRSLN.objects.filter(MAIFINYEAR = selected_year, delete_flag=False, MAVRLYCODE__in = descendants, ID__in = all_mod_id).values('ID', 'MAVRLYCODE', 'MAVPRSLNO', 'MADVRSNDATETIME', 'MAVRLYCODE_id__location_code', 'MAVDESC', 'MAVPRCHFROM', 'MAVALCNCODE_id__MAVALCN', 'MANTTLCOST', 'MAVCRTRC', 'MAVACTV', 'DEPTCODE_id__MAVDEPTNAME', 'status_flag1','MAVDIVCODE','MAVUSERCODE','MAVLOCN','created_by_user_id__MAV_userdesig','workflow_status','form_status','version','MAVDRFTPRSLNO','MAVGMSANC','MAVDRMSANC','MRSANC', 'RBSANC','MAIFINYEAR','MODEOFSANCTION','MAVPRSLTYPE').order_by('-ID')
    
    
    
    for transaction in transactions:
        w_id = transaction['workflow_id']
        get_data = list(custom_filter(lambda x: x['workflow_id'] == w_id, all_id_current_status))
        
        if get_data:
            i = get_data[0]
            mod_id = i['mod_id']
            
            if mod_id not in workflow_dict:
                get_data11 = list(custom_filter(lambda x: x['workflow_id'] == w_id and x['status'] == 9, list(transactions)))
                if get_data11:
                    get_data11 = get_data11[0]
                else:
                    get_data11 = {}
                workflow_dict[mod_id] = {'status':i['status_id__status_name'],
                'pending_with':i['pending_with_id__MAV_userdesig'],
                'workflow_id':w_id,
                'cost': get_data11.get('vetted_cost', None),
                'qty': get_data11.get('vetted_qty', None),
                'sanc_by': get_data11.get('by_user_id__MAV_userdesig', None),
                'all_status':[]}
            
            workflow_dict[mod_id]['all_status'].append({
                'status': transaction['status'],
                'by_user': transaction['by_user'],
                'rly_id': transaction['by_user__MAV_rlycode'],
                'to_user': transaction['to_user'],
                'reply': transaction['reply'],
                
            })

    rly_map = build_railway_map()    
       
    for i in obj:
        form_status  = i['form_status']
        id = i['prslno']
        get_data = workflow_dict.get(id, None)
        obj_railway, obj_division = find_div_railway_optimized(i['rly_id'], rly_map)
        i.update({'obj_railway': obj_railway, 'obj_division': obj_division})
        

        if get_data == None:
            i.update({'update_status': ' - ', 'update_pending': None, 'workflow_id' : None, 'cost': None, 'qty': None, 'sanc_by': None})
        else:
            i.update({'update_status': get_data['status'], 'update_pending': get_data['pending_with'], 'workflow_id': get_data['workflow_id'], 'cost': get_data['cost'], 'qty': get_data['qty'], 'sanc_by': get_data['sanc_by']})
        
        if form_status == 0 and i['created_by_user_id__MAV_userdesig'] == cuser.MAV_userdesig and i['workflow_status'] != 2 and i['update_pending'] == None:
            i.update({'draft_type':'D'})
            draft_data.append(i)

        elif form_status == 0 and i['created_by_user_id__MAV_userdesig'] == cuser.MAV_userdesig and i['workflow_status'] != 2:
            i.update({'draft_type':'W'})
            draft_data.append(i)
        
        if form_status == 1:
            if get_data != None:
                data = get_data['all_status']
                status14 = list(custom_filter(lambda x: x['status'] == 14, data))
                df = 'N'
                hf = 'N' 
                railway_user = None
                div_user = None
                for ii in status14:
                    rly_id = ii['rly_id']
                    if hf == 'N':
                        railway_of_user = find_railway_optimized(rly_id, rly_map)
                        if railway_of_user == rly_id:
                            hf = 'Y'
                            railway_user = ii['by_user']
                    if df == 'N':
                        division_of_user = find_div_optimized(rly_id, rly_map)
                        if division_of_user == rly_id:
                            df = 'Y'
                            div_user = ii['by_user']

                if railway_user == None or div_user == None:
                    status10 = list(custom_filter(lambda x: x['status'] == 10, data))
                    
                    for ii in status10:
                        rly_id = ii['rly_id']
                        reply = ii['reply']
                        
                        if railway_user == None:
                            railway_of_user = find_railway_optimized(rly_id, rly_map)
                            if railway_of_user == rly_id and reply == False:
                                hf = 'P'
                                railway_user = ii['by_user']
                            elif railway_of_user == rly_id and reply == True:
                                hf = 'R'
                                railway_user = ii['by_user']

                        if div_user == None:
                            division_of_user = find_div_optimized(rly_id, rly_map)
                            if division_of_user == rly_id and reply == False:
                                df = 'P'
                                div_user = ii['by_user']
                            if division_of_user == rly_id and reply == True:
                                df = 'R'
                                div_user = ii['by_user']
                i.update({'hf': hf, 'df': df})
                if hf == 'Y' or df == 'Y' or hf == 'P' or df == 'P' or hf == 'R' or df == 'R':
                    vetted.append(i)
                else:
                    unvetted.append(i)
                
            else:
                unvetted.append(i)
                i.update({'hf':'N', 'df':'N'})

             
            finalized_data.append(i)

        if i['workflow_status'] == 2:
            rejected.append(i)
        elif i['workflow_status'] == 9:
            sanction.append(i)
        
        # if i['MAVGMSANC'] == 'Y':
            
        #     gmpower.append(i)

        if get_data != None:
            data = get_data['all_status']
            status5 = list(custom_filter(lambda x: x['status'] == 5, data))
            if len(status5):
                approved.append(i)

    years = []
    years1 = list(range(2020, current_year + 3))
    years1.reverse()  
    for i in years1:
        years.append(str(i) + '-' + str(i+1)[2:])
    if selected_year:
        selected_year = selected_year
    context = {
        'selected_year': selected_year,
        'obj':obj,
        'years':years,
        'obj_all':len(obj),
        'draft_data':draft_data,
        'draft_data_len':len(draft_data),
        'finalized_data':finalized_data,
        'finalized_data_len':len(finalized_data),
        'vetted':vetted,
        'vetted_len':len(vetted),
        'unvetted':unvetted,
        'unvetted_len':len(unvetted), 
        'rejected':rejected,
        'rejected_len':len(rejected),

        'approved':approved,
        'approved_len':len(approved),
        'gmpower':gmpower,
        'gmpower_len':len(gmpower),
        'sanction':sanction,
        'sanction_len':len(sanction),
    }
    return render(request, 'list_of_rsp_proposal.html', context)    
    


def rsp_document_pdf(request,id, *args, **kwargs):
    import datetime
    workflow = rm.mem_rspproposal.objects.filter(prslno = id).all().order_by('-prslno')
    encrpt = encryption_decription()
    attac_count = 1
    merge_list = []
    file_obj = FileFormatter()
    username = request.user.MAV_username
    directory = "media/converted"  
    prefix = username
    excluding_keyword = 'final'
    proposal_type = 'Draft RSP Proposal'
    file_no = 'XXXXX'
    for i in workflow:
        if i.form_status == 1:
            proposal_type = 'RSP Proposal'
            file_no = id
        
        railway = find_railway(i.rly_id)
        division = find_div(i.rly_id)
        p = list(railwayLocationMaster.objects.filter(rly_unit_code = division).values(
        'rly_unit_code','location_code','location_type','parent_location_code','parent_rly_unit_code'))
        division = p[0]['location_code']
        p = list(railwayLocationMaster.objects.filter(rly_unit_code = railway).values(
            'rly_unit_code','location_code','location_type','parent_location_code','parent_rly_unit_code'))
        railway = p[0]['location_code']
        just = i.justification
        if just != None:
            try:
                just = encrpt.decryptWithAesEinspect(just)
            except:
                just = just
        else:
            just = ''
        remarks_data = i.remarks
        if remarks_data != None:
            try:
                remarks_data = encrpt.decryptWithAesEinspect(remarks_data)
            except:
                remarks_data = remarks_data
        else:
            remarks_data = ''
        rorrem = i.rorremarks
        if rorrem != None:
            try:
                rorrem = encrpt.decryptWithAesEinspect(rorrem)
            except:
                rorrem = rorrem
        else:
            rorrem = ''
    uploaded_file = list(rm.med_rspproposal_attachments.objects.filter(prslno = id).values().order_by('id'))
    merge_image = []
    for i in uploaded_file:
        up_file = i['attachments']
        up_relative_path = f'media/{up_file}'
        up_abs_path = os.path.abspath(up_relative_path)
        file_type = file_obj.determine_file_type(up_abs_path)
        
        if file_type != 'Unknown':
            try:
                if file_type == 'PDF':
                    folder_abs_path = os.path.abspath('media/converted')
                    blank_abs_path = f'{folder_abs_path}/{username}_0.pdf'
                    # out_abs_path1 = f'{folder_abs_path}/{username}_00.pdf'
                    file_obj.create_blank_pdf(blank_abs_path)
                    title = f'Attachement-{attac_count}'
                    out_abs_path = f'{folder_abs_path}/{username}_{attac_count}.pdf'
                    # file_obj.resize_pdf_to_a4(up_abs_path, out_abs_path1)
                    file_obj.add_title_to_first_page(up_abs_path, out_abs_path, title)
                    merge_list.append(out_abs_path)
                    merge_image.append(up_file)

                elif file_type == 'Image':
                    title = f'Attachement-{attac_count}'
                    folder_abs_path = os.path.abspath('media/converted')
                    out_abs_path = f'{folder_abs_path}/{username}_{attac_count}.pdf'
                    file_obj.convert_image_to_pdf(up_abs_path,out_abs_path,title)
                    merge_list.append(out_abs_path)

                attac_count += 1
            except:
                pass
    
    workflow_data = list(workflow_transaction.objects.filter(workflow_id_id__mod_id = id, pull_back = False, workflow_id_id__type_id = 2).values(
            'trans_id','workflow_id','status','date','remarks','read_flag','status_id__status_name','by_user','to_user','by_user_id__MAV_userdesig','to_user_id__MAV_userdesig','doc',
            'workflow_id_id__type_id','workflow_id_id__doc_url','workflow_id_id__mod_id','workflow_id_id__mod_name','workflow_id_id__type_id_id__type_name',
            'workflow_id_id__pending_with_id__MAV_userdesig','workflow_id_id__url','vetted_qty','vetted_cost', 'purpose_int_for'
        ).order_by('trans_id'))
    
    vetted_details = []
    sanction_details = []
    for i in range(len(workflow_data)):
        status = workflow_data[i]['status']
        ref_no = ''
        if status in [7,13]:
            frm = workflow_data[i]['by_user'] 
            to = workflow_data[i]['to_user']
            for j in range(i,len(workflow_data)):
                if workflow_data[j]['by_user'] == to and workflow_data[j]['to_user'] == frm:
                    ref_no =  '(' +str(workflow_data[j]['trans_id']) +')'
                    break
        
        workflow_data[i].update({'ref_no':ref_no})
        if workflow_data[i]['to_user'] == None:
            workflow_data[i].update({'to_user_id__MAV_userdesig':'-'})
        if(workflow_data[i]['remarks'] == 'Initiated By Self'):
            remarks = ''
        else:
            remarks = encrpt.decryptWithAesEinspect(workflow_data[i]['remarks'])
        if status in [14]:
            vetted_details.append({
                'vetted_by': workflow_data[i]['by_user_id__MAV_userdesig'],
                'vetted_on': workflow_data[i]['date'],
                'vetted_qty': workflow_data[i]['vetted_qty'],
                'vetted_cost': workflow_data[i]['vetted_cost'],
                'remarks': remarks})
        
        elif status in [9]:
            sanction_details.append({
                'vetted_by': workflow_data[i]['by_user_id__MAV_userdesig'],
                'vetted_on': workflow_data[i]['date'],
                'vetted_qty': workflow_data[i]['vetted_qty'],
                'vetted_cost': workflow_data[i]['vetted_cost'],
                'remarks': remarks})


        if workflow_data[i]['doc'] == None or workflow_data[i]['doc'] == '':
            attachement = '  --  '
        else:

            attachement = 'Workflow-'+str(attac_count)
            up_file = workflow_data[i]['doc']
            up_relative_path = f'media/{up_file}'
            up_abs_path = os.path.abspath(up_relative_path)
            file_type = file_obj.determine_file_type(up_abs_path)
            
            if file_type != 'Unknown':
                try:
                    if file_type == 'PDF':
                        folder_abs_path = os.path.abspath('media/converted')
                        blank_abs_path = f'{folder_abs_path}/{username}_0.pdf'
                        file_obj.create_blank_pdf(blank_abs_path)
                        title = f'Workflow-{attac_count}'
                        out_abs_path = f'{folder_abs_path}/{username}_{attac_count}.pdf'
                        file_obj.add_title_to_first_page(up_abs_path, out_abs_path, title)
                        merge_list.append(out_abs_path)

                    elif file_type == 'Image':
                        title = f'Workflow-{attac_count}'
                        folder_abs_path = os.path.abspath('media/converted')
                        out_abs_path = f'{folder_abs_path}/{username}_{attac_count}.pdf'
                        file_obj.convert_image_to_pdf(up_abs_path,out_abs_path,title)
                        merge_list.append(out_abs_path)

                    attac_count += 1
                except:
                    pass

        
        workflow_data[i].update({'attachement':attachement,'remarks':remarks})
    
    
    for i in workflow:
        basic_cost = float(i.basiccost)
        gst = float(i.gst)
        enhm = float(i.enhm)
        basic_v = basic_cost + (basic_cost * (gst / 100))
        cont_v = basic_v + (basic_v * (enhm / 100))
        i.basic_v = f"{basic_v:.2f}"
        i.cont_v = f"{cont_v:.2f}"

    
    actual_data, not_present_image = show_changes_rsp(id, merge_image, attac_count)

    context = {
        "actual_data": actual_data,
        "actual_data_len": len(actual_data),
        'workflow':workflow,
        'railway':railway,
        'division':division,
        'just':just,
        'remarks':remarks_data,
        'uploaded_file':uploaded_file,
        'rorrem':rorrem,
        'workflow_data':workflow_data,
        'workflow_len':len(workflow_data),
        'vetted_details':vetted_details,
        'len_vetted_details':len(vetted_details),
        'sanction_details':sanction_details,
        'len_sanction_details':len(sanction_details)

    }
    
    folder_abs_path = os.path.abspath('media/converted')
    file_name = f'{username}_main.pdf'
    file_obj.render_to_file_pdfkit('rsp_document_pdf.html', context, file_name, file_no, proposal_type)
    file_name = f'{folder_abs_path}/{file_name}'
    file_name = os.path.abspath(file_name)
    merge_list.insert(0,file_name)

    pdf_path = f'{folder_abs_path}/{username}_final.pdf'
    file_obj.merge_pdfs(merge_list, pdf_path)
    file_obj.delete_files_with_prefix_excluding_keyword(directory, prefix, excluding_keyword)

    
    with open(pdf_path, 'rb') as pdf_file:
        pdf_content = pdf_file.read()
        response = HttpResponse(pdf_content, content_type='application/pdf')        
        response['Content-Disposition'] = 'inline; filename="file.pdf"'
        return response
    
############################################

###BULK

from django.shortcuts import render, redirect
from .forms import FinancialYearForm
from .models import  rsp_bulk_item_detail  # Assuming your proposal data is in a model called RSPProposal

def proposal_form_view(request):
    if request.method == 'POST':
        form = FinancialYearForm(request.POST)
        if form.is_valid():
            financial_year = form.cleaned_data['financial_year']

            # Check if proposals for the selected financial year already exist
            existing_proposals = rsp_bulk_prsl_sum.objects.filter(financial_year=financial_year)

            if existing_proposals.exists():
                # If data exists for the selected financial year, render the prompt page
                return render(request, 'confirm_proposal_action.html', {
                    'financial_year': financial_year,
                    'existing_proposals': existing_proposals  # Pass proposals to the template if needed
                })
            else:
                # Generate a new proposal_id for a new proposal
                proposal_id = generate_proposal_id(financial_year)

                # Create a new rsp_bulk_prsl_sum instance with the generated proposal_id
                proposal = rsp_bulk_prsl_sum(
                    financial_year=financial_year,
                    proposal_id=proposal_id,
                    created_by_id=request.user.MAV_username,
                    created_by_user_id = request.user.MAV_userid
                )
                proposal.save()  # Save the new proposal

                # Redirect to the proposal data view
                return redirect('proposal_data_view', financial_year=financial_year, proposal_id=proposal_id)
    else:
        form = FinancialYearForm()

    return render(request, 'proposal_form.html', {'form': form})

def biproposals(request, *args, **kwargs):
    id = request.GET.get('id')
    proposal = rsp_bulk_prsl_sum.objects.filter(id_key=id).first()
    if not proposal:
        return HttpResponse('Something went wrong, please try after some time.')


    return redirect('proposal_data_view', financial_year=proposal.financial_year, proposal_id=proposal.proposal_id)


from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
@login_required
# def proposal_data_view(request, financial_year, proposal_id):
#     # Filter proposals based on the financial_year and proposal_id, excluding deleted records
#     all_proposals = rsp_bulk_item_detail.objects.filter(
#         proposal_id__financial_year=financial_year,
#         proposal_id__proposal_id=proposal_id,
#         deleteflag=False
#     ).order_by('id')  # Order by 'id' or other field to maintain consistency

#     # Set up pagination (Show 10 proposals per page)
#     paginator = Paginator(all_proposals, 10)
#     page_number = request.GET.get('page')
#     page_obj = paginator.get_page(page_number)

#     # Fetch proposal data
#     proposal = rsp_bulk_prsl_sum.objects.filter(proposal_id=proposal_id).first()
#     if not proposal:
#         created_by = "Unknown"
#         no_of_items = 0
#         id_key = 0
#     else:
#         created_by = proposal.created_by_id or "Unknown"
#         no_of_items = all_proposals.count()  # Total items across all pages
#         id_key = proposal.id_key

#     # Calculate the starting serial number based on the page
#     start_serial_number = (page_obj.number - 1) * paginator.per_page

#     # Generate updated serial numbers for items on the current page
#     for index, item in enumerate(page_obj.object_list, start=start_serial_number + 1):
#         item.serial_number = index  # Assign a new serial number to each item in the current page

#     total_cost = all_proposals.aggregate(total=Sum('cost'))['total'] or 0
    
#     ### BI PROPOASAL
#     type_id = list(workflow_type.objects.filter(module_name = 'BI').values('type_id'))
#     if len(type_id):
#         type_id = type_id[0]['type_id']
#     else:
#         type_id = 0
#     permission = list(workflow_user_power.objects.filter(user_flag = type_id, for_user = request.user.MAV_userid).values())
#     if len(permission) == 0:
#         user_lvl = request.user.MAV_userlvlcode.MAV_userlvlcode
#         permission = list(MED_userlvls.objects.filter(delete_flag = False, MAV_userlvlcode = user_lvl).values())
    
#     finalize = False
#     initiate = False
#     draft = True
#     revise = False
#     add_btn = True
#     if len(permission) > 0:
#         finalize = permission[0]['finalize']
#         initiate = permission[0]['drafting']
#     if id_key != 0:
#         pending_with = workflow_activity_request.objects.filter(mod_id = id_key,type_id__in = workflow_type.objects.filter(module_name = 'BI').values('type_id') ).first()
#         pending_with = pending_with.pending_with_id if pending_with else None
#         form_status = proposal.form_status
#         user_id = request.user.MAV_userid
#         if form_status == 1:
#             draft = False
#             finalize = False

#         if pending_with != None:
#             initiate = False

#         if form_status == 1 and pending_with == user_id:
#             revise = True if permission[0]['revise'] else False


#         elif form_status == 0 and pending_with != user_id and pending_with != None:
#              draft = False
#     if draft == False and revise == False:
#         add_btn = False
    
#     return render(request, 'proposal_data.html', {
#         'id_key':id_key,
#         'financial_year': financial_year,
#         'proposal_id': proposal_id,
#         'proposals': page_obj,  # Pass paginated results
#         'created_by': created_by,
#         'no_of_items': no_of_items,  # Total count of items
#         'paginator': paginator,
#         'page_obj': page_obj,
#         'start_serial_number': start_serial_number,  # Pass start serial number for the current page
#         'total_cost': total_cost,
#         'finalize': finalize,
#         'initiate' : initiate,
#         'draft' : draft,
#         'revise' : revise,
#         'add_btn': add_btn
#     })

def proposal_data_view(request, financial_year, proposal_id):
    # Filter proposals based on the financial_year and proposal_id, excluding deleted records
    all_proposals = rsp_bulk_item_detail.objects.filter(
        proposal_id__financial_year=financial_year,
        proposal_id__proposal_id=proposal_id,
        deleteflag=False
    ).order_by('id')  # Order by 'id' or other field to maintain consistency

    # Set up pagination (Show 10 proposals per page)
    paginator = Paginator(all_proposals, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Fetch proposal data
    proposal = rsp_bulk_prsl_sum.objects.filter(proposal_id=proposal_id).first()
    if not proposal:
        created_by = "Unknown"
        no_of_items = 0
        id_key = 0
    else:
        created_by = proposal.created_by_id or "Unknown"
        no_of_items = all_proposals.count()  # Total items across all pages
        id_key = proposal.id_key

    # Calculate the starting serial number based on the page
    start_serial_number = (page_obj.number - 1) * paginator.per_page

    # Generate updated serial numbers for items on the current page
    for index, item in enumerate(page_obj.object_list, start=start_serial_number + 1):
        item.serial_number = index  # Assign a new serial number to each item in the current page

    total_cost = all_proposals.aggregate(total=Sum('cost'))['total'] or 0
    if proposal:
        proposal.totalcost = str(total_cost)  # Convert to string as the field is a CharField
        proposal.save()

    ### BI PROPOASAL
    type_id = list(workflow_type.objects.filter(module_name = 'BI').values('type_id'))
    if len(type_id):
        type_id = type_id[0]['type_id']
    else:
        type_id = 0
    permission = list(workflow_user_power.objects.filter(user_flag = type_id, for_user = request.user.MAV_userid).values())
    if len(permission) == 0:
        user_lvl = request.user.MAV_userlvlcode.MAV_userlvlcode
        permission = list(MED_userlvls.objects.filter(delete_flag = False, MAV_userlvlcode = user_lvl).values())
    
    print(permission,id_key)
    finalize = False
    initiate = False
    draft = True
    revise = False
    add_btn = True
    if len(permission) > 0:
        finalize = permission[0]['finalize']
        initiate = permission[0]['drafting']
    if id_key != 0:
        pending_with = workflow_activity_request.objects.filter(mod_id = id_key,type_id__in = workflow_type.objects.filter(module_name = 'BI').values('type_id') ).first()
        pending_with = pending_with.pending_with_id if pending_with else None
        form_status = proposal.form_status
        user_id = request.user.MAV_userid
        print(form_status,user_id,pending_with)
        if form_status == 1:
            draft = False
            finalize = False

        if pending_with != None:
            initiate = False

        if form_status == 1 and pending_with == user_id:
            revise = True if permission[0]['revise'] else False


        elif form_status == 0 and pending_with != user_id and pending_with != None:
             draft = False
    if draft == False and revise == False:
        add_btn = False
    print(add_btn)
    return render(request, 'proposal_data.html', {
        'id_key':id_key,
        'financial_year': financial_year,
        'proposal_id': proposal_id,
        'proposals': page_obj,  # Pass paginated results
        'created_by': created_by,
        'no_of_items': no_of_items,  # Total count of items
        'paginator': paginator,
        'page_obj': page_obj,
        'start_serial_number': start_serial_number,  # Pass start serial number for the current page
        'total_cost': total_cost,
        'finalize': finalize,
        'initiate' : initiate,
        'draft' : draft,
        'revise' : revise,
        'add_btn': add_btn
    })



def bi_document_pdf(request,id, *args, **kwargs):

    encrpt = encryption_decription()
    attac_count = 1
    merge_list = []
    file_obj = FileFormatter()
    username = request.user.MAV_username
    directory = "media/converted"  
    prefix = username
    excluding_keyword = 'final'

    proposal = rsp_bulk_prsl_sum.objects.filter(id_key=id).first()
    created_by = proposal.created_by_id or "Unknown"
    id_key = proposal.id_key
    financial_year = proposal.financial_year
    proposal_id = proposal.proposal_id
    created_date = proposal.created_on
    all_proposals = rsp_bulk_item_detail.objects.filter(
        proposal_id__financial_year=financial_year,
        proposal_id__proposal_id=proposal_id,
    ).order_by('id')
    no_of_items = all_proposals.count() 
    total_cost = all_proposals.aggregate(total=Sum('cost'))['total'] or 0
    all_proposals = all_proposals.all()
    for i in all_proposals:
        
        attachement = 'Attachement-'+str(attac_count)
        up_file = i.file
        up_relative_path = f'media/{up_file}'
        up_abs_path = os.path.abspath(up_relative_path)
        file_type = file_obj.determine_file_type(up_abs_path)
        
        if file_type != 'Unknown':
            try:
                if file_type == 'PDF':
                    folder_abs_path = os.path.abspath('media/converted')
                    blank_abs_path = f'{folder_abs_path}/{username}_0.pdf'
                    file_obj.create_blank_pdf(blank_abs_path)
                    title = f'Attachement-{attac_count}'
                    out_abs_path = f'{folder_abs_path}/{username}_{attac_count}.pdf'
                    file_obj.add_title_to_first_page(up_abs_path, out_abs_path, title)
                    merge_list.append(out_abs_path)

                elif file_type == 'Image':
                    title = f'Attachement-{attac_count}'
                    folder_abs_path = os.path.abspath('media/converted')
                    out_abs_path = f'{folder_abs_path}/{username}_{attac_count}.pdf'
                    file_obj.convert_image_to_pdf(up_abs_path,out_abs_path,title)
                    merge_list.append(out_abs_path)

                attac_count += 1
            except:
                pass
        else:
            attachement = '  -  ' 
        i.attachement = attachement
        
    workflow_data = list(workflow_transaction.objects.filter(workflow_id_id__mod_id = id, pull_back = False, workflow_id_id__type_id = 4).values(
            'trans_id','workflow_id','status','date','remarks','read_flag','status_id__status_name','by_user','to_user','by_user_id__MAV_userdesig','to_user_id__MAV_userdesig','doc',
            'workflow_id_id__type_id','workflow_id_id__doc_url','workflow_id_id__mod_id','workflow_id_id__mod_name','workflow_id_id__type_id_id__type_name',
            'workflow_id_id__pending_with_id__MAV_userdesig','workflow_id_id__url','vetted_qty','vetted_cost', 'purpose_int_for'
        ).order_by('trans_id'))
    
    vetted_details = []
    sanction_details = []
    for i in range(len(workflow_data)):
        status = workflow_data[i]['status']
        ref_no = ''
        if status in [7,13]:
            frm = workflow_data[i]['by_user'] 
            to = workflow_data[i]['to_user']
            for j in range(i,len(workflow_data)):
                if workflow_data[j]['by_user'] == to and workflow_data[j]['to_user'] == frm:
                    ref_no =  '(' +str(workflow_data[j]['trans_id']) +')'
                    break
        
        workflow_data[i].update({'ref_no':ref_no})
        if workflow_data[i]['to_user'] == None:
            workflow_data[i].update({'to_user_id__MAV_userdesig':'-'})
        if(workflow_data[i]['remarks'] == 'Initiated By Self'):
            remarks = ''
        else:
            remarks = encrpt.decryptWithAesEinspect(workflow_data[i]['remarks'])
        if status in [14]:
            vetted_details.append({
                'vetted_by': workflow_data[i]['by_user_id__MAV_userdesig'],
                'vetted_on': workflow_data[i]['date'],
                'vetted_qty': workflow_data[i]['vetted_qty'],
                'vetted_cost': workflow_data[i]['vetted_cost'],
                'remarks': remarks})
        
        elif status in [9]:
            sanction_details.append({
                'vetted_by': workflow_data[i]['by_user_id__MAV_userdesig'],
                'vetted_on': workflow_data[i]['date'],
                'vetted_qty': workflow_data[i]['vetted_qty'],
                'vetted_cost': workflow_data[i]['vetted_cost'],
                'remarks': remarks})


        if workflow_data[i]['doc'] == None or workflow_data[i]['doc'] == '':
            attachement = '  --  '
        else:

            attachement = 'Workflow-'+str(attac_count)
            up_file = workflow_data[i]['doc']
            up_relative_path = f'media/{up_file}'
            up_abs_path = os.path.abspath(up_relative_path)
            file_type = file_obj.determine_file_type(up_abs_path)
            
            if file_type != 'Unknown':
                try:
                    if file_type == 'PDF':
                        folder_abs_path = os.path.abspath('media/converted')
                        blank_abs_path = f'{folder_abs_path}/{username}_0.pdf'
                        file_obj.create_blank_pdf(blank_abs_path)
                        title = f'Workflow-{attac_count}'
                        out_abs_path = f'{folder_abs_path}/{username}_{attac_count}.pdf'
                        file_obj.add_title_to_first_page(up_abs_path, out_abs_path, title)
                        merge_list.append(out_abs_path)

                    elif file_type == 'Image':
                        title = f'Workflow-{attac_count}'
                        folder_abs_path = os.path.abspath('media/converted')
                        out_abs_path = f'{folder_abs_path}/{username}_{attac_count}.pdf'
                        file_obj.convert_image_to_pdf(up_abs_path,out_abs_path,title)
                        merge_list.append(out_abs_path)

                    attac_count += 1
                except:
                    pass

        
        workflow_data[i].update({'attachement':attachement,'remarks':remarks})
    
    

    context = {
        'financial_year':financial_year,
        'created_by':created_by,
        'proposal_id':proposal_id,
        'no_of_items':no_of_items,
        'total_cost':total_cost,
        'created_date':created_date,
        'all_proposals':all_proposals,
         'workflow_data':workflow_data,
        'workflow_len':len(workflow_data),
        'vetted_details':vetted_details,
        'len_vetted_details':len(vetted_details),
        'sanction_details':sanction_details,
        'len_sanction_details':len(sanction_details)
    }

    proposal_type = 'Bulk Indent RSP'
    status = proposal.form_status
    file_no = proposal_id
    if status == 0:
        proposal_type = 'Draft Bulk Indent RSP'
        file_no = 'XXXXX'
    
    folder_abs_path = os.path.abspath('media/converted')
    file_name = f'{username}_main.pdf'
    file_obj.render_to_file_pdfkit('bi_document_pdf.html', context, file_name, file_no, proposal_type)
    file_name = f'{folder_abs_path}/{file_name}'
    file_name = os.path.abspath(file_name)

    file_name = os.path.abspath(file_name)


    merge_list.insert(0,file_name)
    pdf_path = f'{folder_abs_path}/{username}_final.pdf'
    file_obj.merge_pdfs(merge_list, pdf_path)
    file_obj.delete_files_with_prefix_excluding_keyword(directory, prefix, excluding_keyword)

    
    with open(pdf_path, 'rb') as pdf_file:
        pdf_content = pdf_file.read()
        response = HttpResponse(pdf_content, content_type='application/pdf')        
        response['Content-Disposition'] = 'inline; filename="file.pdf"'
        return response
    

def generate_proposal_id(financial_year):
    # Extract the last two digits of the financial year
    year_part = financial_year[-2:]
    
    # Filter proposals for the current financial year
    last_proposal = rsp_bulk_prsl_sum.objects.filter(
        proposal_id__startswith=f"BI{year_part}"
    ).order_by('-proposal_id').first()

    if last_proposal:
        # Extract the last serial number
        proposal_id = last_proposal.proposal_id
        if len(proposal_id) >= 8 and proposal_id.startswith("BI"):
            last_serial_number_str = proposal_id[6:]
            try:
                last_serial_number = int(last_serial_number_str)
            except ValueError:
                last_serial_number = 0
        else:
            last_serial_number = 0
        new_serial_number = last_serial_number + 1
    else:
        new_serial_number = 1

    # Keep trying to generate a unique proposal_id
    new_proposal_id = None
    while True:
        new_serial_number_str = str(new_serial_number).zfill(2)
        new_proposal_id = f"BI{year_part}{new_serial_number_str}"
        
        # Check if the new proposal_id is unique
        if not rsp_bulk_prsl_sum.objects.filter(proposal_id=new_proposal_id).exists():
            break  # Break the loop if the proposal_id is unique
        
        # Increment serial number and try again
        new_serial_number += 1

    return new_proposal_id



from django.http import JsonResponse
from .models import rsp_bulk_item_detail

def save_item_data(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        item_id = data.get('item_id')  # Get item_id from the data (if exists)

        # If item_id exists, update the existing item
        if item_id:
            try:
                item = rsp_bulk_item_detail.objects.get(id=item_id)
                item.desc = data['desc']
                item.quantity = data['quantity']
                item.unit = data['unit']
                item.rs_type = data['rs_type']
                item.alloc = data['alloc']
                item.cost = data['cost']
                item.req_type = data['req_type']
                item.department_code = data['department_code']
                item.rly_unit_code = data['rly_unit_code']
                item.justification = data['justification']
                item.status = data['status']
                if request.FILES.get('file'):
                    item.file = request.FILES.get('file')  # Update the file if provided
                item.save()
            except rsp_bulk_item_detail.DoesNotExist:
                return JsonResponse({'success': False, 'error': 'Item does not exist'}, status=404)

        # Otherwise, create a new item
        else:
            item = rsp_bulk_item_detail.objects.create(
                desc=data['desc'],
                quantity=data['quantity'],
                unit=data['unit'],
                rs_type=data['rs_type'],
                alloc=data['alloc'],
                cost=data['cost'],
                req_type=data['req_type'],
                department_code=data['department_code'],
                rly_unit_code=data['rly_unit_code'],
                justification=data['justification'],
                status=data['status'],
                file=request.FILES.get('file')
            )

        # Fetch serial number based on current number of rows for the proposal
        serial_no = rsp_bulk_item_detail.objects.filter(proposal_id=item.proposal_id).count()

        return JsonResponse({
            'success': True,
            'item_id': item.id,
            'serial_no': serial_no,
            'desc': item.desc,
            'quantity': item.quantity,
            'unit': str(item.unit),  # Convert ForeignKey to string
            'rs_type': str(item.rs_type),  # Convert ForeignKey to string
            'alloc': str(item.alloc),  # Convert ForeignKey to string
            'cost': item.cost,
        })

    return JsonResponse({'success': False}, status=400)




from django.shortcuts import render, redirect
from .models import rsp_bulk_item_detail
from .forms import BulkItemForm
from django.core.files.storage import FileSystemStorage


@login_required
def add_item_form_view(request, financial_year, proposal_id):
    view_only = request.GET.get('view_only') == 'True'
    item_id = request.POST.get('item_id') or request.GET.get('item_id')  # Get item_id from POST or GET
    item_instance = None
    uploaded_files = []
    
    # Fetch item instance if item_id is passed
    if item_id:
        item_instance = get_object_or_404(rsp_bulk_item_detail, pk=item_id)

    if request.method == 'POST':
        # Use item_instance for updating an existing item, or create a new one
        form = BulkItemForm(request.POST, request.FILES, instance=item_instance)

        if form.is_valid():
            new_item = form.save(commit=False)
            if not item_instance:  # Only assign proposal_id if it's a new item
                new_item.proposal_id = rsp_bulk_prsl_sum.objects.get(proposal_id=proposal_id)  # Link proposal ID
                new_item.created_on = timezone.now()
                new_item.created_by = request.user.MAV_username
            
            new_item.modified_on = timezone.now()
            new_item.modified_by = request.user.MAV_username
            new_item.save()

            # Handle multiple file uploads
            if request.FILES.getlist('file'):
                files = request.FILES.getlist('file')
                fs = FileSystemStorage()

                for file in files:
                    filename = fs.save(file.name, file)
                    new_item.file.save(filename, file)  # Save each file to the item
                    uploaded_files.append({
                        'name': file.name,
                        'url': fs.url(filename)
                    })
                new_item.save()  # Save files associated with the new_item
            # AJAX request handling for total cost calculation and response
            if request.is_ajax():
                total_cost = new_item.proposal_id.rsp_bulk_item_detail_set.aggregate(total=Sum('cost'))['total']
                return JsonResponse({
                    'success': True,
                    'item_id': new_item.id,
                    'total_cost': total_cost,
                    'uploaded_files': uploaded_files
                })
                
            else:
                return redirect('proposal_data_view', financial_year=financial_year, proposal_id=proposal_id)
        else:
            if request.is_ajax():
                return JsonResponse({'success': False, 'errors': form.errors}, status=400)
    else:
        # Render form for GET requests, either for editing or viewing
        form = BulkItemForm(instance=item_instance)

        # Provide uploaded files for display if editing an item
        if item_instance and item_instance.file:
            fs = FileSystemStorage()
            uploaded_files.append({
                'name': item_instance.file.name,
                'url': fs.url(item_instance.file.name)
            })

    if item_id == None:
        item_id = ''
    context = {
        'form': form,
        'financial_year': financial_year,
        'proposal_id': proposal_id,
        'readonly': view_only,  # Pass read-only mode to template if applicable
        'uploaded_files': uploaded_files,  # Files for display
        'is_edit': bool(item_id),  # Indicate if it's edit mode
        'item_id':item_id,
    }

    return render(request, 'add_item_form.html', context)


from django.http import JsonResponse
from .models import rsp_bulk_prsl_sum
from django.utils import timezone

from django.utils import timezone
from django.http import JsonResponse
from .models import rsp_bulk_prsl_sum, rsp_bulk_item_detail

def save_proposal(request):
    if request.method == 'POST':
        try:
            # Get the data from the request
            proposal_id = request.POST.get('proposal_id')
            financial_year = request.POST.get('financial_year')
            status = request.POST.get('status')  # Get the status ('final' or 'draft')

            # Count the total number of items, filtering by proposal and financial year
            all_proposals = rsp_bulk_item_detail.objects.filter(
                proposal_id__proposal_id=proposal_id,
                proposal_id__financial_year=financial_year,
                deleteflag=False
            )
            no_of_items = all_proposals.count()

            # Fetch the existing proposal or create a new one if it doesn't exist
            proposal, created = rsp_bulk_prsl_sum.objects.get_or_create(proposal_id=proposal_id, financial_year=financial_year)

            # Update the fields
            proposal.no_of_items = no_of_items
            proposal.created_on = proposal.created_on or timezone.now()  # Set created_on if not already set
            proposal.modified_on = timezone.now()  # Automatically update modified_on field
            proposal.status = status  # Set status to either 'final' or 'draft'
            if status == 'final':
                proposal.form_status = 1
            # Update the created_by, pending_with fields using the hrms_reference of the logged-in user
            # if hasattr(request.user, 'hrms_reference'):
            #     hrms_reference = request.user.hrms_reference
            #     proposal.created_by_id = hrms_reference.ipas_employee_id
            #     proposal.created_by_emp = hrms_reference.hrms_employee_id
            #     proposal.pending_with_emp = hrms_reference.hrms_employee_id

            # Save the proposal
            proposal.save()

            # Return success response
            return JsonResponse({'success': True})

        except Exception as e:
            # Handle any exceptions and return an error response
            return JsonResponse({'success': False, 'error': str(e)})



from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from django.db.models import Sum

from django.shortcuts import get_object_or_404, redirect
from django.db.models import Sum
from .models import rsp_bulk_item_detail, rsp_bulk_prsl_sum

from django.http import JsonResponse

from django.db.models import Sum
import logging

# Set up a logger for debugging
logger = logging.getLogger(__name__)

from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.db.models import Sum
import logging

# Set up a logger for debugging
logger = logging.getLogger(__name__)

def delete_item(request, item_id):
    try:
        if request.method == 'POST':
            # Fetch the item based on the item ID
            item = get_object_or_404(rsp_bulk_item_detail, pk=item_id)

            # Mark the item as deleted (set deleteflag instead of deleting)
            item.deleteflag = True
            item.save()

            # Get the proposal associated with the item
            proposal = item.proposal_id

            # Recalculate total cost and item count for the proposal
            total_cost = proposal.rsp_bulk_item_detail_set.filter(deleteflag=False).aggregate(total=Sum('cost'))['total'] or 0
            total_items = proposal.rsp_bulk_item_detail_set.filter(deleteflag=False).count()

            # Update the proposal fields
            proposal.no_of_items = total_items
            # Assuming `total_cost` field exists in the proposal model; if not, ensure to define it
            proposal.total_cost = total_cost  
            proposal.save()

            # Return success response
            return JsonResponse({'success': True, 'message': 'Item deleted successfully.'})

    except rsp_bulk_item_detail.DoesNotExist:
        logger.error(f"Item with ID {item_id} does not exist.")
        return JsonResponse({'error': 'Item not found.'}, status=404)

    except Exception as e:
        # Log the exception for debugging
        logger.exception(f"Error occurred while deleting item {item_id}: {str(e)}")
        return JsonResponse({'error': str(e)}, status=500)

    # If the request is not POST, return a method error
    return JsonResponse({'error': 'Invalid request method.'}, status=400)



def view_item(request, item_id):
    # print(f"Viewing item with ID: {item_id}")  
    item = get_object_or_404(rsp_bulk_item_detail, pk=item_id)
    proposal = get_object_or_404(rsp_bulk_prsl_sum, proposal_id=item.proposal_id)  # Adjusted field
    context = {
        'item': item,
        'readonly': True,
        'financial_year': proposal.financial_year,
        'proposal_id': proposal.proposal_id,
    }
    return render(request, 'add_item_form.html', context)


def edit_item(request, item_id):
    # Fetch the item to be edited
    item = get_object_or_404(rsp_bulk_item_detail, pk=item_id)
    proposal = get_object_or_404(rsp_bulk_prsl_sum, proposal_id=item.proposal_id_id)
    if request.method == 'POST':
        # Initialize the form with the existing item instance
        form = BulkItemForm(request.POST, request.FILES, instance=item)

        if form.is_valid():
            # Save the updated instance without changing the proposal_id
            updated_item = form.save(commit=False)
            updated_item.save()  # This should update the existing record, not create a new one

            # Handle multiple file uploads if needed
            if request.FILES.getlist('file'):
                files = request.FILES.getlist('file')
                fs = FileSystemStorage()
                for file in files:
                    filename = fs.save(file.name, file)
                    # Associate these files with the existing item if needed

            if request.is_ajax():
                return JsonResponse({
                    'success': True
                })
            else:
                return redirect('proposal_data_view', financial_year=proposal.financial_year, proposal_id=proposal.proposal_id)
    else:
        # If GET request, pre-fill the form with existing data
        form = BulkItemForm(instance=item)

    context = {
        'form': form,
        'readonly': False,
        'financial_year': proposal.financial_year,
        'proposal_id': proposal.proposal_id,
        'is_edit': True,  # Indicates that we are in edit mode
        'item': item,  # Pass the item to the template to get the item_id
    }
    return render(request, 'add_item_form.html', context)







from django.shortcuts import render
from .models import rsp_bulk_prsl_sum

from django.core.paginator import Paginator
from django.db.models import Sum

# def bulk_indent_proposals_view(request):
#     # Fetch all proposals and order by 'created_on'
#     proposals = rsp_bulk_prsl_sum.objects.all().order_by('-created_on')

#     # Add items count and total cost for each proposal
#     for proposal in proposals:
#         proposal.items_count = proposal.rsp_bulk_item_detail_set.count()  # Count the related items
#         proposal.total_cost = proposal.rsp_bulk_item_detail_set.aggregate(Sum('cost'))['cost__sum'] or 0  # Aggregate total cost

#     # Implement pagination
#     paginator = Paginator(proposals, 10)  # Show 10 proposals per page
#     page_number = request.GET.get('page')  # Get the current page number from the request
#     page_obj = paginator.get_page(page_number)  # Get the paginated page

#     context = {
#         'page_obj': page_obj,  # Pass the paginated object to the template
#     }

#     return render(request, 'bulk_indent_proposals.html', context)

def bulk_indent_proposals_view(request):
    # Get the current year
    current_year = datetime.datetime.now().year
    cuser = request.user 
    selected_year = Noneselected_year = str(current_year) + '-' + str(current_year+1)[2:]
    
    descendants = set()
    descendants = fetch_descendants(cuser.MAV_rlycode_id, descendants)
    descendants.add(cuser.MAV_rlycode_id)


    if request.method == 'POST':
        selected_year = request.POST.get('selected_year')

    if not selected_year or request.POST.get('show_all'):
        obj = rsp_bulk_prsl_sum.objects.filter(rly__in = descendants).values('id_key', 'form_status', 'created_by_user_id__MAV_userdesig','workflow_status','created_on', 'created_by_id', 'pending_with_id', 'proposal_id', 'financial_year' , 'date', 'no_of_items','totalcost','rly_id')
        
    else:
        obj = rsp_bulk_prsl_sum.objects.filter(financial_year = selected_year, rly__in = descendants).values('id_key',  'form_status', 'created_by_user_id__MAV_userdesig','workflow_status','created_on', 'created_by_id', 'pending_with_id' , 'proposal_id', 'financial_year' , 'date', 'no_of_items','totalcost','rly_id')

    

    draft_data = []
    finalized_data = []
    vetted = []
    unvetted = []
    rejected = []
    approved = []
    gmpower = []
    sanction = []

    all_id = [i['id_key'] for i in obj]  
    all_id_current_status = list(workflow_activity_request.objects.filter(mod_id__in = all_id, type_id__in = workflow_type.objects.filter(module_name = 'BI').values('type_id') ).values('status_id__status_name','pending_with_id__MAV_userdesig','workflow_id','mod_id'))
    workflow_dict = {}
    add_list = list(general_workflow_logic.objects.filter(code = 'View', user_flag = 'RSP').values('not_req_coordinator_id'))
    if len(add_list):
        add_list = add_list[0]['not_req_coordinator_id'].split(',')
    cuser_id = request.user.MAV_userid

    if request.session["userrole"] in add_list:
        transactions = workflow_transaction.objects.filter(workflow_id__in = [i['workflow_id'] for i in all_id_current_status],pull_back = False).values('workflow_id','status','by_user','by_user__MAV_rlycode','to_user','to_user__MAV_rlycode','reply','trans_id','vetted_qty','vetted_cost', 'by_user_id__MAV_userdesig').order_by('-trans_id')
    else:
        transactions = workflow_transaction.objects.filter(Q(by_user = cuser_id) | Q(to_user =cuser_id ), workflow_id__in = [i['workflow_id'] for i in all_id_current_status],pull_back = False).values('workflow_id','workflow_id_id__mod_id','status','by_user','by_user__MAV_rlycode','to_user','to_user__MAV_rlycode','reply','trans_id','vetted_qty','vetted_cost', 'by_user_id__MAV_userdesig').order_by('-trans_id')
        all_mod_id = [item['workflow_id_id__mod_id'] for item in transactions]
        selected_year = str(selected_year)
        obj = rsp_bulk_prsl_sum.objects.filter(Q(id_key__in = all_mod_id) | Q(created_by_emp = request.user.MAV_userid),financial_year = selected_year, rly__in = descendants).values('id_key',  'form_status', 'created_by_user_id__MAV_userdesig','workflow_status','created_on', 'created_by_id', 'pending_with_id' , 'proposal_id', 'financial_year' , 'date', 'no_of_items','totalcost','rly_id')

    for transaction in transactions:
        w_id = transaction['workflow_id']
        get_data = list(custom_filter(lambda x: x['workflow_id'] == w_id, all_id_current_status))
        
        if get_data:
            i = get_data[0]
            mod_id = i['mod_id']
            
            if mod_id not in workflow_dict:
                get_data11 = list(custom_filter(lambda x: x['workflow_id'] == w_id and x['status'] == 9, list(transactions)))
                if get_data11:
                    get_data11 = get_data11[0]
                else:
                    get_data11 = {}
                workflow_dict[mod_id] = {'status':i['status_id__status_name'],
                'pending_with':i['pending_with_id__MAV_userdesig'],
                'workflow_id':w_id,
                'cost': get_data11.get('vetted_cost', None),
                'qty': get_data11.get('vetted_qty', None),
                'sanc_by': get_data11.get('by_user_id__MAV_userdesig', None),
                'all_status':[]}
            
            workflow_dict[mod_id]['all_status'].append({
                'status': transaction['status'],
                'by_user': transaction['by_user'],
                'rly_id': transaction['by_user__MAV_rlycode'],
                'to_user': transaction['to_user'],
                'reply': transaction['reply'],
                
            })

    rly_map = build_railway_map()       
    
    for i in obj:
        form_status = i['form_status']  # Access the status field correctly
        id_key = i['id_key']  # Use dot notation for fields
        obj_railway, obj_division = find_div_railway_optimized(i['rly_id'], rly_map)
        i.update({'obj_railway': obj_railway, 'obj_division': obj_division})
        
        get_data = workflow_dict.get(id_key, None)
        if get_data == None:
            i.update({'update_status': ' - ', 'update_pending': None, 'workflow_id' : None})
        else:
            i.update({'update_status': get_data['status'], 'update_pending': get_data['pending_with'], 'workflow_id': get_data['workflow_id']})
        
        # Append to draft_data based on form_status and conditions
        if form_status == 0 and i['created_by_user_id__MAV_userdesig'] == cuser.MAV_userdesig and i['workflow_status'] != 2 and i['update_pending'] == None:
            i.update({'draft_type':'D'})
            draft_data.append(i)
        
        elif form_status == 0 and i['created_by_user_id__MAV_userdesig'] == cuser.MAV_userdesig and i['workflow_status'] != 2:
            i.update({'draft_type':'W'})
            draft_data.append(i)

        if form_status == 1:
            # Handle finalized and vetted logic
            if get_data != None:
                data = get_data['all_status']
                status14 = list(custom_filter(lambda x: x['status'] == 14, data))
                df = 'N'
                hf = 'N' 
                railway_user = None
                div_user = None
                for ii in status14:
                    rly_id = ii['rly_id']
                    if hf == 'N':
                        railway_of_user = find_railway_optimized(rly_id, rly_map)
                        if railway_of_user == rly_id:
                            hf = 'Y'
                            railway_user = ii['by_user']
                    if df == 'N':
                        division_of_user = find_div_optimized(rly_id, rly_map)
                        if division_of_user == rly_id:
                            df = 'Y'
                            div_user = ii['by_user']

                if railway_user == None or div_user == None:
                    status10 = list(custom_filter(lambda x: x['status'] == 10, data))
                    
                    for ii in status10:
                        rly_id = ii['rly_id']
                        reply = ii['reply']
                        
                        if railway_user == None:
                            railway_of_user = find_railway_optimized(rly_id, rly_map)
                            if railway_of_user == rly_id and reply == False:
                                hf = 'P'
                                railway_user = ii['by_user']
                            elif railway_of_user == rly_id and reply == True:
                                hf = 'R'
                                railway_user = ii['by_user']

                        if div_user == None:
                            division_of_user = find_div_optimized(rly_id, rly_map)
                            if division_of_user == rly_id and reply == False:
                                df = 'P'
                                div_user = ii['by_user']
                            if division_of_user == rly_id and reply == True:
                                df = 'R'
                                div_user = ii['by_user']
                i.update({'hf': hf, 'df': df})
                if hf == 'Y' or df == 'Y' or hf == 'P' or df == 'P' or hf == 'R' or df == 'R':
                    vetted.append(i)
                else:
                    unvetted.append(i)
                
            else:
                unvetted.append(i)
                i.update({'hf':'N', 'df':'N'})

             
            finalized_data.append(i)

        if i['workflow_status'] == 2:
            rejected.append(i)
        elif i['workflow_status'] == 9:
            sanction.append(i)
        # if i.MAVGMSANC == 'Y':
        #     gmpower.append(i)

        if get_data != None:
            data = get_data['all_status']
            status5 = list(custom_filter(lambda x: x['status'] == 5, data))
            if len(status5):
                approved.append(i)

    # for proposal in obj:
    #     proposal['items_count'] = proposal.rsp_bulk_item_detail_set.count()  # Count the related items
    #     proposal['total_cost'] = proposal.rsp_bulk_item_detail_set.aggregate(Sum('cost'))['cost__sum'] or 0  # Aggregate total cost

    # Implement pagination
    paginator = Paginator(obj, 10)  # Show 10 proposals per page
    page_number = request.GET.get('page')  # Get the current page number from the request
    page_obj = paginator.get_page(page_number)  # Get the paginated page
    total_records = paginator.count
    # all_proposals = rsp_bulk_item_detail.objects.filter(
    #     proposal_id__financial_year=selected_year,
    #     proposal_id__proposal_id=id_key,
    # ).order_by('id')
    # total_cost = all_proposals.aggregate(total=Sum('cost'))['total'] or 0

    years = []
    
    years1 = list(range(2020, current_year + 3))
    years1.reverse()  
    for i in years1:
        years.append(str(i) + '-' + str(i+1)[2:])
    if selected_year:
        selected_year = selected_year

    context = {
        'page_obj': page_obj,  # Pass the paginated object to the template
        # 'obj_all': len(page_obj),
        'obj_all': total_records,
        'years': years,
        'selected_year': selected_year,  # Pass the selected year to the template
        # 'total_cost':total_cost,
        'obj': obj,
        'draft_data': draft_data,
        'draft_data_len': len(draft_data),
        'finalized_data': finalized_data,
        'finalized_data_len': len(finalized_data),
        'vetted': vetted,
        'vetted_len': len(vetted),
        'unvetted': unvetted,
        'unvetted_len': len(unvetted), 
        'rejected': rejected,
        'rejected_len': len(rejected),
        'approved': approved,
        'approved_len': len(approved),
        'gmpower': gmpower,
        'gmpower_len': len(gmpower),
        'sanction': sanction,
        'sanction_len': len(sanction),
    }

    return render(request, 'bulk_indent_proposals.html', context)



from django.views.decorators.http import require_POST
@require_POST
def delete_proposal(request):
    if request.method == 'POST':
        try:
            # Get the proposal ID and financial year from the request
            proposal_id = request.POST.get('proposal_id')
            financial_year = request.POST.get('financial_year')

            # Fetch the proposal and delete it
            proposal = rsp_bulk_prsl_sum.objects.get(proposal_id=proposal_id, financial_year=financial_year)
            id_key = proposal.id_key
            
            if workflow_activity_request.objects.filter(mod_id = id_key,type_id__in = workflow_type.objects.filter(module_name = 'BI').values('type_id') ).exists():
                msg = f'Cannot Delete, as this Proposal is already present in Workflow.'
                return JsonResponse({'success': True,'msg':msg,'type':'N'})
            
            proposal.delete()

            # Return success response
            return JsonResponse({'success': True,'msg':'Proposal deleted successfully!','type':'D'})

        except rsp_bulk_prsl_sum.DoesNotExist:
            # Handle case where the proposal does not exist
            return JsonResponse({'success': False, 'error': 'Proposal not found.'})

        except Exception as e:
            # Handle any other exceptions
            return JsonResponse({'success': False, 'error': str(e)})
        


def existing_proposal_data(request, financial_year):
    proposals = rsp_bulk_prsl_sum.objects.filter(financial_year=financial_year)
    return render(request, 'existing_proposal_data.html', {
        'proposals': proposals,
        'financial_year': financial_year
    })



# def create_new_proposal(request, financial_year):
    # Generate a new proposal_id
    new_proposal_id = generate_proposal_id(financial_year)
    
    # Assuming you have a 'created_by' or 'created_by_id' field in your model, adjust this accordingly
    proposal = rsp_bulk_prsl_sum.objects.create(
        financial_year=financial_year,
        proposal_id=new_proposal_id,
        status='Draft',
        created_by_id=request.user.MAV_username,  # Ensure this field exists in your model
        created_by_user_id = request.user.MAV_userid
    )

    # Redirect to the proposal data view with the newly generated proposal_id
    return redirect('proposal_data_view', financial_year=financial_year, proposal_id=new_proposal_id)

def create_new_proposal(request, financial_year):
    # Generate a new proposal_id
    new_proposal_id = generate_proposal_id(financial_year)
    user_railway = railwayLocationMaster.objects.get(rly_unit_code=request.session['rly'])
    # Assuming you have a 'created_by' or 'created_by_id' field in your model, adjust this accordingly
    proposal = rsp_bulk_prsl_sum.objects.create(
        financial_year=financial_year,
        proposal_id=new_proposal_id,
        status='Draft',
        created_by_id=request.user.MAV_username,  # Ensure this field exists in your model
        created_by_user_id = request.user.MAV_userid,
        rly=user_railway
        
    )

    # Redirect to the proposal data view with the newly generated proposal_id
    return redirect('proposal_data_view', financial_year=financial_year, proposal_id=new_proposal_id)




### MISC

from .models import misc_rsp_bulk_prsl_sum, misc_rsp_bulk_item_detail
from .forms import MiscBulkItemForm, MiscFinancialYearForm

@login_required
# def misc_proposal_data_view(request, financial_year, proposal_id):
#     # Filter proposals based on the financial_year and proposal_id, excluding deleted records
#     all_proposals = misc_rsp_bulk_item_detail.objects.filter(
#         proposal_id__financial_year=financial_year,
#         proposal_id__proposal_id=proposal_id,
#         deleteflag=False
#     ).order_by('id')  # Order by 'id' or other field to maintain consistency

#     # Set up pagination (Show 10 proposals per page)
#     paginator = Paginator(all_proposals, 10)
#     page_number = request.GET.get('page')
#     page_obj = paginator.get_page(page_number)

#     # Fetch proposal data
#     proposal = misc_rsp_bulk_prsl_sum.objects.filter(proposal_id=proposal_id).first()
#     if not proposal:
#         created_by = "Unknown"
#         no_of_items = 0
#         id_key = 0
#     else:
#         created_by = proposal.created_by_id or "Unknown"
#         no_of_items = all_proposals.count()  # Total items across all pages
#         id_key = proposal.id_key
#     # Calculate the starting serial number based on the page
#     start_serial_number = (page_obj.number - 1) * paginator.per_page

#     # Generate updated serial numbers for items on the current page
#     for index, item in enumerate(page_obj.object_list, start=start_serial_number + 1):
#         item.serial_number = index  # Assign a new serial number to each item in the current page

#     total_cost = all_proposals.aggregate(total=Sum('cost'))['total'] or 0

#     ### MISC PROPOASAL
#     type_id = list(workflow_type.objects.filter(module_name = 'MISC').values('type_id'))
#     if len(type_id):
#         type_id = type_id[0]['type_id']
#     else:
#         type_id = 0
#     permission = list(workflow_user_power.objects.filter(user_flag = type_id, for_user = request.user.MAV_userid).values())
#     if len(permission) == 0:
#         user_lvl = request.user.MAV_userlvlcode.MAV_userlvlcode
#         permission = list(MED_userlvls.objects.filter(delete_flag = False, MAV_userlvlcode = user_lvl).values())
    
#     finalize = False
#     initiate = False
#     draft = True
#     revise = False
#     add_btn = True
#     if len(permission) > 0:
#         finalize = permission[0]['finalize']
#         initiate = permission[0]['drafting']
#     if id_key != 0:
#         pending_with = workflow_activity_request.objects.filter(mod_id = id_key,type_id__in = workflow_type.objects.filter(module_name = 'MISC').values('type_id') ).first()
#         pending_with = pending_with.pending_with_id if pending_with else None
#         form_status = proposal.form_status
#         user_id = request.user.MAV_userid
#         if form_status == 1:
#             draft = False
#             finalize = False

#         if pending_with != None:
#             initiate = False

#         if form_status == 1 and pending_with == user_id:
#             revise = True if permission[0]['revise'] else False
#         elif form_status == 0 and pending_with != user_id and pending_with != None:
#              draft = False
#     if draft == False and revise == False:
#         add_btn = False
    

#     return render(request, 'misc_proposal_data.html', {
#         'id_key':id_key,
#         'financial_year': financial_year,
#         'proposal_id': proposal_id,
#         'proposals': page_obj,  # Pass paginated results
#         'created_by': created_by,
#         'no_of_items': no_of_items,  # Total count of items
#         'paginator': paginator,
#         'page_obj': page_obj,
#         'start_serial_number': start_serial_number,  # Pass start serial number for the current page
#         'total_cost': total_cost,
#         'finalize': finalize,
#         'initiate' : initiate,
#         'draft' : draft,
#         'revise' : revise,
#         'add_btn': add_btn
#     })

def misc_proposal_data_view(request, financial_year, proposal_id):
    # Filter proposals based on the financial_year and proposal_id, excluding deleted records
    all_proposals = misc_rsp_bulk_item_detail.objects.filter(
        proposal_id__financial_year=financial_year,
        proposal_id__proposal_id=proposal_id,
        deleteflag=False
    ).order_by('id')  # Order by 'id' or other field to maintain consistency

    # Set up pagination (Show 10 proposals per page)
    paginator = Paginator(all_proposals, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Fetch proposal data
    proposal = misc_rsp_bulk_prsl_sum.objects.filter(proposal_id=proposal_id).first()
    if not proposal:
        created_by = "Unknown"
        no_of_items = 0
        id_key = 0
    else:
        created_by = proposal.created_by_id or "Unknown"
        no_of_items = all_proposals.count()  # Total items across all pages
        id_key = proposal.id_key
    # Calculate the starting serial number based on the page
    start_serial_number = (page_obj.number - 1) * paginator.per_page

    # Generate updated serial numbers for items on the current page
    for index, item in enumerate(page_obj.object_list, start=start_serial_number + 1):
        item.serial_number = index  # Assign a new serial number to each item in the current page

    total_cost = all_proposals.aggregate(total=Sum('cost'))['total'] or 0
    if proposal:
        proposal.totalcost = str(total_cost)  # Convert to string as the field is a CharField
        proposal.save()

    ### MISC PROPOASAL
    type_id = list(workflow_type.objects.filter(module_name = 'MISC').values('type_id'))
    if len(type_id):
        type_id = type_id[0]['type_id']
    else:
        type_id = 0
    permission = list(workflow_user_power.objects.filter(user_flag = type_id, for_user = request.user.MAV_userid).values())
    if len(permission) == 0:
        user_lvl = request.user.MAV_userlvlcode.MAV_userlvlcode
        permission = list(MED_userlvls.objects.filter(delete_flag = False, MAV_userlvlcode = user_lvl).values())
    
    finalize = False
    initiate = False
    draft = True
    revise = False
    add_btn = True
    if len(permission) > 0:
        finalize = permission[0]['finalize']
        initiate = permission[0]['drafting']
    if id_key != 0:
        pending_with = workflow_activity_request.objects.filter(mod_id = id_key,type_id__in = workflow_type.objects.filter(module_name = 'MISC').values('type_id') ).first()
        pending_with = pending_with.pending_with_id if pending_with else None
        form_status = proposal.form_status
        user_id = request.user.MAV_userid
        if form_status == 1:
            draft = False
            finalize = False

        if pending_with != None:
            initiate = False

        if form_status == 1 and pending_with == user_id:
            revise = True if permission[0]['revise'] else False
        elif form_status == 0 and pending_with != user_id and pending_with != None:
             draft = False
    if draft == False and revise == False:
        add_btn = False
    

    return render(request, 'misc_proposal_data.html', {
        'id_key':id_key,
        'financial_year': financial_year,
        'proposal_id': proposal_id,
        'proposals': page_obj,  # Pass paginated results
        'created_by': created_by,
        'no_of_items': no_of_items,  # Total count of items
        'paginator': paginator,
        'page_obj': page_obj,
        'start_serial_number': start_serial_number,  # Pass start serial number for the current page
        'total_cost': total_cost,
        'finalize': finalize,
        'initiate' : initiate,
        'draft' : draft,
        'revise' : revise,
        'add_btn': add_btn
    })


def misc_document_pdf(request,id, *args, **kwargs):

    encrpt = encryption_decription()
    attac_count = 1
    merge_list = []
    file_obj = FileFormatter()
    username = request.user.MAV_username
    directory = "media/converted"  
    prefix = username
    excluding_keyword = 'final'

    proposal = misc_rsp_bulk_prsl_sum.objects.filter(id_key=id).first()
    created_by = proposal.created_by_id or "Unknown"
    id_key = proposal.id_key
    financial_year = proposal.financial_year
    proposal_id = proposal.proposal_id
    created_date = proposal.created_on
    all_proposals = misc_rsp_bulk_item_detail.objects.filter(
        proposal_id__financial_year=financial_year,
        proposal_id__proposal_id=proposal_id,
    ).order_by('id')
    no_of_items = all_proposals.count() 
    total_cost = all_proposals.aggregate(total=Sum('cost'))['total'] or 0
    all_proposals = all_proposals.all()
    for i in all_proposals:
        
        attachement = 'Attachement-'+str(attac_count)
        up_file = i.file
        up_relative_path = f'media/{up_file}'
        up_abs_path = os.path.abspath(up_relative_path)
        file_type = file_obj.determine_file_type(up_abs_path)
        
        if file_type != 'Unknown':
            try:
                if file_type == 'PDF':
                    folder_abs_path = os.path.abspath('media/converted')
                    blank_abs_path = f'{folder_abs_path}/{username}_0.pdf'
                    file_obj.create_blank_pdf(blank_abs_path)
                    title = f'Attachement-{attac_count}'
                    out_abs_path = f'{folder_abs_path}/{username}_{attac_count}.pdf'
                    file_obj.add_title_to_first_page(up_abs_path, out_abs_path, title)
                    merge_list.append(out_abs_path)

                elif file_type == 'Image':
                    title = f'Attachement-{attac_count}'
                    folder_abs_path = os.path.abspath('media/converted')
                    out_abs_path = f'{folder_abs_path}/{username}_{attac_count}.pdf'
                    file_obj.convert_image_to_pdf(up_abs_path,out_abs_path,title)
                    merge_list.append(out_abs_path)

                attac_count += 1
            except:
                pass
        else:
            attachement = '  -  ' 
        i.attachement = attachement
    
    workflow_data = list(workflow_transaction.objects.filter(workflow_id_id__mod_id = id, pull_back = False, workflow_id_id__type_id = 5).values(
            'trans_id','workflow_id','status','date','remarks','read_flag','status_id__status_name','by_user','to_user','by_user_id__MAV_userdesig','to_user_id__MAV_userdesig','doc',
            'workflow_id_id__type_id','workflow_id_id__doc_url','workflow_id_id__mod_id','workflow_id_id__mod_name','workflow_id_id__type_id_id__type_name',
            'workflow_id_id__pending_with_id__MAV_userdesig','workflow_id_id__url','vetted_qty','vetted_cost','purpose_int_for'
        ).order_by('trans_id'))
    
    vetted_details = []
    sanction_details = []
    for i in range(len(workflow_data)):
        status = workflow_data[i]['status']
        ref_no = ''
        if status in [7,13]:
            frm = workflow_data[i]['by_user'] 
            to = workflow_data[i]['to_user']
            for j in range(i,len(workflow_data)):
                if workflow_data[j]['by_user'] == to and workflow_data[j]['to_user'] == frm:
                    ref_no =  '(' +str(workflow_data[j]['trans_id']) +')'
                    break
        
        workflow_data[i].update({'ref_no':ref_no})
        if workflow_data[i]['to_user'] == None:
            workflow_data[i].update({'to_user_id__MAV_userdesig':'-'})
        if(workflow_data[i]['remarks'] == 'Initiated By Self'):
            remarks = ''
        else:
            remarks = encrpt.decryptWithAesEinspect(workflow_data[i]['remarks'])
        if status in [14]:
            vetted_details.append({
                'vetted_by': workflow_data[i]['by_user_id__MAV_userdesig'],
                'vetted_on': workflow_data[i]['date'],
                'vetted_qty': workflow_data[i]['vetted_qty'],
                'vetted_cost': workflow_data[i]['vetted_cost'],
                'remarks': remarks})
        
        elif status in [9]:
            sanction_details.append({
                'vetted_by': workflow_data[i]['by_user_id__MAV_userdesig'],
                'vetted_on': workflow_data[i]['date'],
                'vetted_qty': workflow_data[i]['vetted_qty'],
                'vetted_cost': workflow_data[i]['vetted_cost'],
                'remarks': remarks})


        if workflow_data[i]['doc'] == None or workflow_data[i]['doc'] == '':
            attachement = '  --  '
        else:

            attachement = 'Workflow-'+str(attac_count)
            up_file = workflow_data[i]['doc']
            up_relative_path = f'media/{up_file}'
            up_abs_path = os.path.abspath(up_relative_path)
            file_type = file_obj.determine_file_type(up_abs_path)
            
            if file_type != 'Unknown':
                try:
                    if file_type == 'PDF':
                        folder_abs_path = os.path.abspath('media/converted')
                        blank_abs_path = f'{folder_abs_path}/{username}_0.pdf'
                        file_obj.create_blank_pdf(blank_abs_path)
                        title = f'Workflow-{attac_count}'
                        out_abs_path = f'{folder_abs_path}/{username}_{attac_count}.pdf'
                        file_obj.add_title_to_first_page(up_abs_path, out_abs_path, title)
                        merge_list.append(out_abs_path)

                    elif file_type == 'Image':
                        title = f'Workflow-{attac_count}'
                        folder_abs_path = os.path.abspath('media/converted')
                        out_abs_path = f'{folder_abs_path}/{username}_{attac_count}.pdf'
                        file_obj.convert_image_to_pdf(up_abs_path,out_abs_path,title)
                        merge_list.append(out_abs_path)

                    attac_count += 1
                except:
                    pass

        
        workflow_data[i].update({'attachement':attachement,'remarks':remarks})
    
    context = {
        'financial_year':financial_year,
        'created_by':created_by,
        'proposal_id':proposal_id,
        'no_of_items':no_of_items,
        'total_cost':total_cost,
        'created_date':created_date,
        'all_proposals':all_proposals,
        'workflow_data':workflow_data,
        'workflow_len':len(workflow_data),
        'vetted_details':vetted_details,
        'len_vetted_details':len(vetted_details),
        'sanction_details':sanction_details,
        'len_sanction_details':len(sanction_details)
    }

    proposal_type = 'Miscellaneous Bulk Indent RSP'
    status = proposal.form_status
    file_no = proposal_id
    if status == 0:
        proposal_type = 'Draft Miscellaneous Bulk Indent RSP'
        file_no = 'XXXXX'
    
    folder_abs_path = os.path.abspath('media/converted')
    file_name = f'{username}_main.pdf'
    file_obj.render_to_file_pdfkit('misc_document_pdf.html', context, file_name, file_no, proposal_type)
    file_name = f'{folder_abs_path}/{file_name}'
    file_name = os.path.abspath(file_name)

    file_name = os.path.abspath(file_name)


    merge_list.insert(0,file_name)
    pdf_path = f'{folder_abs_path}/{username}_final.pdf'
    file_obj.merge_pdfs(merge_list, pdf_path)
    file_obj.delete_files_with_prefix_excluding_keyword(directory, prefix, excluding_keyword)

    
    with open(pdf_path, 'rb') as pdf_file:
        pdf_content = pdf_file.read()
        response = HttpResponse(pdf_content, content_type='application/pdf')        
        response['Content-Disposition'] = 'inline; filename="file.pdf"'
        return response
  

# def misc_bulk_indent_proposals_view(request):
#     # Fetch all proposals and order by 'created_on'
#     proposals = misc_rsp_bulk_prsl_sum.objects.all().order_by('-created_on')

#     # Add items count and total cost for each proposal
#     for proposal in proposals:
#         proposal.items_count = proposal.misc_rsp_bulk_item_detail_set.count()  # Count the related items
#         proposal.total_cost = proposal.misc_rsp_bulk_item_detail_set.aggregate(Sum('cost'))['cost__sum'] or 0  # Aggregate total cost

#     # Implement pagination
#     paginator = Paginator(proposals, 10)  # Show 10 proposals per page
#     page_number = request.GET.get('page')  # Get the current page number from the request
#     page_obj = paginator.get_page(page_number)  # Get the paginated page

#     context = {
#         'page_obj': page_obj,  # Pass the paginated object to the template
#     }

#     return render(request, 'misc_bulk_indent_proposals.html', context)


def misc_bulk_indent_proposals_view(request):
    # Fetch all proposals and order by 'created_on'
    current_year = datetime.datetime.now().year
    cuser = request.user 
    selected_year = str(current_year) + '-' + str(current_year+1)[2:]
   

    descendants = set()
    descendants = fetch_descendants(cuser.MAV_rlycode_id, descendants)
    descendants.add(cuser.MAV_rlycode_id)

    # Capture the selected year from the POST request
    if request.method == 'POST':
        selected_year = request.POST.get('selected_year')

    if not selected_year or request.POST.get('show_all'):
        obj = misc_rsp_bulk_prsl_sum.objects.filter(rly__in = descendants).values('id_key', 'form_status', 'created_by_user_id__MAV_userdesig','workflow_status','created_on', 'created_by_id', 'pending_with_id', 'proposal_id', 'financial_year' , 'date', 'no_of_items','totalcost','rly_id')
        
    else:
        obj = misc_rsp_bulk_prsl_sum.objects.filter(financial_year = selected_year, rly__in = descendants).values('id_key',  'form_status', 'created_by_user_id__MAV_userdesig','workflow_status','created_on', 'created_by_id', 'pending_with_id' , 'proposal_id', 'financial_year' , 'date', 'no_of_items','totalcost','rly_id')



    draft_data = []
    finalized_data = []
    vetted = []
    unvetted = []
    rejected = []
    approved = []
    gmpower = []
    sanction = []

    all_id = [i['id_key'] for i in obj]  # Correct field access using dot notation
    all_id_current_status = list(workflow_activity_request.objects.filter(mod_id__in = all_id, type_id__in = workflow_type.objects.filter(module_name = 'MISC').values('type_id') ).values('status_id__status_name','pending_with_id__MAV_userdesig','workflow_id','mod_id'))
    workflow_dict = {}
    add_list = list(general_workflow_logic.objects.filter(code = 'View', user_flag = 'RSP').values('not_req_coordinator_id'))
    if len(add_list):
        add_list = add_list[0]['not_req_coordinator_id'].split(',')
    cuser_id = request.user.MAV_userid

    if request.session["userrole"] in add_list:
        transactions = workflow_transaction.objects.filter(workflow_id__in = [i['workflow_id'] for i in all_id_current_status],pull_back = False).values('workflow_id','status','by_user','by_user__MAV_rlycode','to_user','to_user__MAV_rlycode','reply','trans_id','vetted_qty','vetted_cost', 'by_user_id__MAV_userdesig').order_by('-trans_id')
    else:
        transactions = workflow_transaction.objects.filter(Q(by_user = cuser_id) | Q(to_user =cuser_id ), workflow_id__in = [i['workflow_id'] for i in all_id_current_status],pull_back = False).values('workflow_id','workflow_id_id__mod_id','status','by_user','by_user__MAV_rlycode','to_user','to_user__MAV_rlycode','reply','trans_id','vetted_qty','vetted_cost', 'by_user_id__MAV_userdesig').order_by('-trans_id')
        all_mod_id = [item['workflow_id_id__mod_id'] for item in transactions]
        selected_year = str(selected_year)
        obj = misc_rsp_bulk_prsl_sum.objects.filter(Q(id_key__in = all_mod_id) | Q(created_by_emp = request.user.MAV_userid),financial_year = selected_year, rly__in = descendants).values('id_key',  'form_status', 'created_by_user_id__MAV_userdesig','workflow_status','created_on', 'created_by_id', 'pending_with_id' , 'proposal_id', 'financial_year' , 'date', 'no_of_items','totalcost','rly_id')

    for transaction in transactions:
        w_id = transaction['workflow_id']
        get_data = list(custom_filter(lambda x: x['workflow_id'] == w_id, all_id_current_status))
        
        if get_data:
            i = get_data[0]
            mod_id = i['mod_id']
            
            if mod_id not in workflow_dict:
                get_data11 = list(custom_filter(lambda x: x['workflow_id'] == w_id and x['status'] == 9, list(transactions)))
                if get_data11:
                    get_data11 = get_data11[0]
                else:
                    get_data11 = {}
                workflow_dict[mod_id] = {'status':i['status_id__status_name'],
                'pending_with':i['pending_with_id__MAV_userdesig'],
                'workflow_id':w_id,
                'cost': get_data11.get('vetted_cost', None),
                'qty': get_data11.get('vetted_qty', None),
                'sanc_by': get_data11.get('by_user_id__MAV_userdesig', None),
                'all_status':[]}
            
            workflow_dict[mod_id]['all_status'].append({
                'status': transaction['status'],
                'by_user': transaction['by_user'],
                'rly_id': transaction['by_user__MAV_rlycode'],
                'to_user': transaction['to_user'],
                'reply': transaction['reply'],
                
            })

    rly_map = build_railway_map()    
    
    for i in obj:
        form_status = i['form_status']  # Access the status field correctly
        id_key = i['id_key']  # Use dot notation for fields
        obj_railway, obj_division = find_div_railway_optimized(i['rly_id'], rly_map)
        i.update({'obj_railway': obj_railway, 'obj_division': obj_division})
        
        get_data = workflow_dict.get(id_key, None)
        if get_data == None:
            i.update({'update_status': ' - ', 'update_pending': None, 'workflow_id' : None})
        else:
            i.update({'update_status': get_data['status'], 'update_pending': get_data['pending_with'], 'workflow_id': get_data['workflow_id']})
        
        # Append to draft_data based on form_status and conditions
        if form_status == 0 and i['created_by_user_id__MAV_userdesig'] == cuser.MAV_userdesig and i['workflow_status'] != 2 and i['update_pending'] == None:
            i.update({'draft_type':'D'})
            draft_data.append(i)
        
        elif form_status == 0 and i['created_by_user_id__MAV_userdesig'] == cuser.MAV_userdesig and i['workflow_status'] != 2:
            i.update({'draft_type':'W'})
            draft_data.append(i)

        if form_status == 1:
            # Handle finalized and vetted logic
            if get_data != None:
                data = get_data['all_status']
                status14 = list(custom_filter(lambda x: x['status'] == 14, data))
                df = 'N'
                hf = 'N' 
                railway_user = None
                div_user = None
                for ii in status14:
                    rly_id = ii['rly_id']
                    if hf == 'N':
                        railway_of_user = find_railway_optimized(rly_id,rly_map)
                        if railway_of_user == rly_id:
                            hf = 'Y'
                            railway_user = ii['by_user']
                    if df == 'N':
                        division_of_user = find_div_optimized(rly_id,rly_map)
                        if division_of_user == rly_id:
                            df = 'Y'
                            div_user = ii['by_user']

                if railway_user == None or div_user == None:
                    status10 = list(custom_filter(lambda x: x['status'] == 10, data))
                    
                    for ii in status10:
                        rly_id = ii['rly_id']
                        reply = ii['reply']
                        
                        if railway_user == None:
                            railway_of_user = find_railway_optimized(rly_id,rly_map)
                            if railway_of_user == rly_id and reply == False:
                                hf = 'P'
                                railway_user = ii['by_user']
                            elif railway_of_user == rly_id and reply == True:
                                hf = 'R'
                                railway_user = ii['by_user']

                        if div_user == None:
                            division_of_user = find_div_optimized(rly_id,rly_map)
                            if division_of_user == rly_id and reply == False:
                                df = 'P'
                                div_user = ii['by_user']
                            if division_of_user == rly_id and reply == True:
                                df = 'R'
                                div_user = ii['by_user']
                i.update({'hf': hf, 'df': df})
                if hf == 'Y' or df == 'Y' or hf == 'P' or df == 'P' or hf == 'R' or df == 'R':
                    vetted.append(i)
                else:
                    unvetted.append(i)
                
            else:
                unvetted.append(i)
                i.update({'hf':'N', 'df':'N'})

             
            finalized_data.append(i)

        if i['workflow_status'] == 2:
            rejected.append(i)
        elif i['workflow_status'] == 9:
            sanction.append(i)
        # if i.MAVGMSANC == 'Y':
        #     gmpower.append(i)

        if get_data != None:
            data = get_data['all_status']
            status5 = list(custom_filter(lambda x: x['status'] == 5, data))
            if len(status5):
                approved.append(i)


    # Add items count and total cost for each proposal
    # for proposal in obj:
    #     proposal.items_count = proposal.misc_rsp_bulk_item_detail_set.count()  # Count the related items
    #     proposal.total_cost = proposal.misc_rsp_bulk_item_detail_set.aggregate(Sum('cost'))['cost__sum'] or 0  # Aggregate total cost

    # Implement pagination
    paginator = Paginator(obj, 10)  # Show 10 proposals per page
    page_number = request.GET.get('page')  # Get the current page number from the request
    page_obj = paginator.get_page(page_number)  # Get the paginated page
    total_records = paginator.count

    years = []
    
    years1 = list(range(2020, current_year + 3))
    years1.reverse()  
    for i in years1:
        years.append(str(i) + '-' + str(i+1)[2:])
    if selected_year:
        selected_year = selected_year

    context = {
        'page_obj': page_obj,  # Pass the paginated object to the template
        # 'obj_all': len(page_obj),
        'obj_all': total_records,
        'years': years,
        'selected_year': selected_year, 
        'obj': obj,
        'draft_data': draft_data,
        'draft_data_len': len(draft_data),
        'finalized_data': finalized_data,
        'finalized_data_len': len(finalized_data),
        'vetted': vetted,
        'vetted_len': len(vetted),
        'unvetted': unvetted,
        'unvetted_len': len(unvetted), 
        'rejected': rejected,
        'rejected_len': len(rejected),
        'approved': approved,
        'approved_len': len(approved),
        'gmpower': gmpower,
        'gmpower_len': len(gmpower),
        'sanction': sanction,
        'sanction_len': len(sanction),
    }

    return render(request, 'misc_bulk_indent_proposals.html', context)


def misc_proposal_form_view(request):
    if request.method == 'POST':
        form = MiscFinancialYearForm(request.POST)
        if form.is_valid():
            financial_year = form.cleaned_data['financial_year']

            # Check if proposals for the selected financial year already exist
            existing_proposals = misc_rsp_bulk_prsl_sum.objects.filter(financial_year=financial_year)

            if existing_proposals.exists():
                # If data exists for the selected financial year, render the prompt page
                return render(request, 'misc_confirm_proposal_action.html', {
                    'financial_year': financial_year,
                    'existing_proposals': existing_proposals  # Pass proposals to the template if needed
                })
            else:
                # Generate a new proposal_id for a new proposal
                proposal_id = misc_generate_proposal_id(financial_year)

                # Create a new rsp_bulk_prsl_sum instance with the generated proposal_id
                proposal = misc_rsp_bulk_prsl_sum(
                    financial_year=financial_year,
                    proposal_id=proposal_id,
                    created_by_id=request.user.MAV_username,
                    created_by_user_id = request.user.MAV_userid
                )
                proposal.save()  # Save the new proposal

                # Redirect to the proposal data view
                return redirect('misc_proposal_data_view', financial_year=financial_year, proposal_id=proposal_id)
    else:
        form = MiscFinancialYearForm()

    return render(request, 'misc_proposal_form.html', {'form': form})

def miscproposals(request, *args, **kwargs):
    id = request.GET.get('id')
    proposal = misc_rsp_bulk_prsl_sum.objects.filter(id_key=id).first()
    if not proposal:
        return HttpResponse('Something went wrong, please try after some time.')
    return redirect('misc_proposal_data_view', financial_year=proposal.financial_year, proposal_id=proposal.proposal_id)


def misc_generate_proposal_id(financial_year):
    # Extract the last two digits of the financial year
    year_part = financial_year[-2:]
    
    # Filter proposals for the current financial year
    last_proposal = misc_rsp_bulk_prsl_sum.objects.filter(
        proposal_id__startswith=f"MI{year_part}"
    ).order_by('-proposal_id').first()

    if last_proposal:
        # Extract the last serial number
        proposal_id = last_proposal.proposal_id
        if len(proposal_id) >= 8 and proposal_id.startswith("MI"):
            last_serial_number_str = proposal_id[6:]
            try:
                last_serial_number = int(last_serial_number_str)
            except ValueError:
                last_serial_number = 0
        else:
            last_serial_number = 0
        new_serial_number = last_serial_number + 1
    else:
        new_serial_number = 1

    # Keep trying to generate a unique proposal_id
    new_proposal_id = None
    while True:
        new_serial_number_str = str(new_serial_number).zfill(2)
        new_proposal_id = f"MI{year_part}{new_serial_number_str}"
        
        # Check if the new proposal_id is unique
        if not misc_rsp_bulk_prsl_sum.objects.filter(proposal_id=new_proposal_id).exists():
            break  # Break the loop if the proposal_id is unique
        
        # Increment serial number and try again
        new_serial_number += 1

    return new_proposal_id



@login_required
def misc_add_item_form_view(request, financial_year, proposal_id):
    # Check if the view is in "view-only" mode
    view_only = request.GET.get('view_only') == 'True'
    
    item_id = request.POST.get('item_id') or request.GET.get('item_id')
    item_instance = None
    uploaded_files = []

    # If an item ID is provided, fetch the item instance
    if item_id:
        item_instance = get_object_or_404(misc_rsp_bulk_item_detail, id=item_id)

    if request.method == 'POST':
        form = MiscBulkItemForm(request.POST, request.FILES, instance=item_instance)
        
        if form.is_valid():
            new_item = form.save(commit=False)
            new_item.proposal_id = misc_rsp_bulk_prsl_sum.objects.get(proposal_id=proposal_id)
            new_item.save()

            # Handling multiple file uploads
            if request.FILES.getlist('file'):
                files = request.FILES.getlist('file')
                fs = FileSystemStorage()

                for file in files:
                    filename = fs.save(file.name, file)
                    uploaded_files.append({
                        'name': file.name,
                        'url': fs.url(filename)
                    })
            
            if request.is_ajax():
                # Return the total cost of all items related to the proposal
                total_cost = new_item.proposal_id.misc_rsp_bulk_item_detail_set.aggregate(total=Sum('cost'))['total']
                return JsonResponse({'success': True, 'item_id': new_item.id, 'total_cost': total_cost, 'uploaded_files': uploaded_files})
            else:
                return redirect('misc_proposal_data_view', financial_year=financial_year, proposal_id=proposal_id)
        else:
            if request.is_ajax():
                return JsonResponse({'success': False, 'errors': form.errors}, status=400)
    else:
        # If the request method is GET, and we are in view-only mode or editing an existing item
        form = MiscBulkItemForm(instance=item_instance)

        # Ensure the queryset for rs_type uses rsp_cat
        form.fields['rs_type'].queryset = rsp_cat.objects.all()  # Adjusted queryset



        # If editing, provide the uploaded files for the current item
        if item_instance and item_instance.file:  # Assuming 'file' field exists in your model
            fs = FileSystemStorage()
            uploaded_files.append({
                'name': item_instance.file.name,
                'url': fs.url(item_instance.file.name)
            })

    if item_id == None:
        item_id = ''
    context = {
        'form': form,
        'financial_year': financial_year,
        'proposal_id': proposal_id,
        'readonly': view_only,  # This will be passed to the template to make the fields read-only if needed
        'uploaded_files': uploaded_files,  # Pass the uploaded files for preview
        'is_edit': bool(item_id),
        'item_id':item_id,
    }

    return render(request, 'misc_add_item_form.html', context)


def misc_save_proposal(request):
    if request.method == 'POST':
        try:
            # Get the data from the request
            proposal_id = request.POST.get('proposal_id')
            financial_year = request.POST.get('financial_year')
            status = request.POST.get('status')  # Get the status ('final' or 'draft')

            # Count the total number of items, filtering by proposal and financial year
            all_proposals = misc_rsp_bulk_item_detail.objects.filter(
                proposal_id__proposal_id=proposal_id,
                proposal_id__financial_year=financial_year,
                deleteflag=False
            )
            no_of_items = all_proposals.count()

            # Fetch the existing proposal or create a new one if it doesn't exist
            proposal, created = misc_rsp_bulk_prsl_sum.objects.get_or_create(proposal_id=proposal_id, financial_year=financial_year)

            # Update the fields
            proposal.no_of_items = no_of_items
            proposal.created_on = proposal.created_on or timezone.now()  # Set created_on if not already set
            proposal.modified_on = timezone.now()  # Automatically update modified_on field
            proposal.status = status  # Set status to either 'final' or 'draft'
            if status == 'final':
                proposal.form_status = 1
            # Update the created_by, pending_with fields using the hrms_reference of the logged-in user
            # if hasattr(request.user, 'hrms_reference'):
            #     hrms_reference = request.user.hrms_reference
            #     proposal.created_by_id = hrms_reference.ipas_employee_id
            #     proposal.created_by_emp = hrms_reference.hrms_employee_id
            #     proposal.pending_with_emp = hrms_reference.hrms_employee_id

            # Save the proposal
            proposal.save()

            # Return success response
            return JsonResponse({'success': True})

        except Exception as e:
            # Handle any exceptions and return an error response
            return JsonResponse({'success': False, 'error': str(e)})
        


@require_POST
def misc_delete_proposal(request):
    if request.method == 'POST':
        try:
            # Get the proposal ID and financial year from the request
            proposal_id = request.POST.get('proposal_id')
            financial_year = request.POST.get('financial_year')

            # Fetch the proposal and delete it
            proposal = misc_rsp_bulk_prsl_sum.objects.get(proposal_id=proposal_id, financial_year=financial_year)
            id_key = proposal.id_key
            
            if workflow_activity_request.objects.filter(mod_id = id_key,type_id__in = workflow_type.objects.filter(module_name = 'MISC').values('type_id') ).exists():
                msg = f'Cannot Delete, as this Proposal is already present in Workflow.'
                return JsonResponse({'success': True,'msg':msg,'type':'N'})
            
            proposal.delete()

            # Return success response
            return JsonResponse({'success': True,'msg':'Proposal deleted successfully!','type':'D'})

            proposal.delete()

            # Return success response
            return JsonResponse({'success': True})

        except misc_rsp_bulk_prsl_sum.DoesNotExist:
            # Handle case where the proposal does not exist
            return JsonResponse({'success': False, 'error': 'Proposal not found.'})

        except Exception as e:
            # Handle any other exceptions
            return JsonResponse({'success': False, 'error': str(e)})
        

def misc_save_item_data(request):
    # print("HHEELLOO")
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            # Create new item in rsp_bulk_item_detail model
            new_item = misc_rsp_bulk_item_detail.objects.create(
                desc=data['desc'],
                quantity=data['quantity'],
                unit=data['unit'],
                rs_type=data['rs_type'],
                alloc=data['alloc'],
                cost=data['cost'],
                req_type=data['req_type'],
                department_code=data['department_code'],
                rly_unit_code=data['rly_unit_code'],
                justification=data['justification'],
                status=data['status'],
                file=request.FILES.get('file')
            )
        
        # Fetch serial number based on current number of rows
            serial_no = misc_rsp_bulk_item_detail.objects.filter(proposal_id=new_item.proposal_id).count()

            return JsonResponse({
                'success': True,
                'item_id': new_item.id,
                'serial_no': serial_no,
                'desc': new_item.desc,
                'quantity': new_item.quantity,
                'unit': str(new_item.unit),  # Convert ForeignKey to string
                'rs_type': str(new_item.rs_type),  # Convert ForeignKey to string
                'alloc': str(new_item.alloc),  # Convert ForeignKey to string
                'cost': new_item.cost,
            })
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=500)

    return JsonResponse({'success': False}, status=400)


def misc_view_item(request, item_id):
    # print(f"Viewing item with ID: {item_id}")  
    item = get_object_or_404(misc_rsp_bulk_item_detail, pk=item_id)
    proposal = get_object_or_404(misc_rsp_bulk_prsl_sum, proposal_id=item.proposal_id)  # Adjusted field
    context = {
        'item': item,
        'readonly': True,
        'financial_year': proposal.financial_year,
        'proposal_id': proposal.proposal_id,
    }
    return render(request, 'misc_add_item_form.html', context)


def misc_edit_item(request, item_id):
    item = get_object_or_404(misc_rsp_bulk_item_detail, pk=item_id)
    proposal = get_object_or_404(misc_rsp_bulk_prsl_sum, proposal_id=item.proposal_id)  # Adjusted field
    context = {
        'item': item,
        'readonly': False,
        'financial_year': proposal.financial_year,
        'proposal_id': proposal.proposal_id,
        'is_edit': True,
    }
    return render(request, 'misc_add_item_form.html', context)



def misc_existing_proposal_data(request, financial_year):
    proposals = misc_rsp_bulk_prsl_sum.objects.filter(financial_year=financial_year)
    return render(request, 'misc_existing_proposal_data.html', {
        'proposals': proposals,
        'financial_year': financial_year
    })



# def misc_create_new_proposal(request, financial_year):
#     # Generate a new proposal_id
#     new_proposal_id = misc_generate_proposal_id(financial_year)
    
#     # Assuming you have a 'created_by' or 'created_by_id' field in your model, adjust this accordingly
#     proposal = misc_rsp_bulk_prsl_sum.objects.create(
#         financial_year=financial_year,
#         proposal_id=new_proposal_id,
#         status='Draft',
#         created_by_id=request.user.MAV_username,  # Ensure this field exists in your model
#         created_by_user_id = request.user.MAV_userid
#     )

#     # Redirect to the proposal data view with the newly generated proposal_id
#     return redirect('misc_proposal_data_view', financial_year=financial_year, proposal_id=new_proposal_id)


def misc_create_new_proposal(request, financial_year):
    # Generate a new proposal_id
    new_proposal_id = misc_generate_proposal_id(financial_year)
    user_railway = railwayLocationMaster.objects.get(rly_unit_code=request.session['rly'])

    # Assuming you have a 'created_by' or 'created_by_id' field in your model, adjust this accordingly
    proposal = misc_rsp_bulk_prsl_sum.objects.create(
        financial_year=financial_year,
        proposal_id=new_proposal_id,
        status='Draft',
        created_by_id=request.user.MAV_username,  # Ensure this field exists in your model
        created_by_user_id = request.user.MAV_userid,
        rly=user_railway
    )

    # Redirect to the proposal data view with the newly generated proposal_id
    return redirect('misc_proposal_data_view', financial_year=financial_year, proposal_id=new_proposal_id)



def get_categories(request):
    rs_type_id = request.GET.get('rs_type_id')  # Get the selected rs_type_id from the request
    
    if rs_type_id:
        # Filter the sub-categories by the selected rs_type
        categories = rsp_sub_cat.objects.filter(cat_code_id=rs_type_id).values('sub_cat_code', 'desc')
        category_list = list(categories)  # Convert QuerySet to list
        return JsonResponse({'categories': category_list})
    else:
        return JsonResponse({'categories': []})  # Return empty list if no rs_type_id



def misc_delete_item(request, item_id):
    try:
        if request.method == 'POST':
            # Fetch the item based on the item ID
            item = get_object_or_404(misc_rsp_bulk_item_detail, pk=item_id)

            # Mark the item as deleted (set deleteflag instead of deleting)
            item.deleteflag = True
            item.save()

            # Get the proposal associated with the item
            proposal = item.proposal_id

            # Recalculate total cost and item count for the proposal
            total_cost = proposal.misc_rsp_bulk_item_detail_set.filter(deleteflag=False).aggregate(total=Sum('cost'))['total'] or 0
            total_items = proposal.misc_rsp_bulk_item_detail_set.filter(deleteflag=False).count()

            # Update the proposal fields
            proposal.no_of_items = total_items
            # Assuming `total_cost` field exists in the proposal model; if not, ensure to define it
            proposal.total_cost = total_cost  
            proposal.save()

            # Return success response
            return JsonResponse({'success': True, 'message': 'Item deleted successfully.'})

    except misc_rsp_bulk_item_detail.DoesNotExist:
        logger.error(f"Item with ID {item_id} does not exist.")
        return JsonResponse({'error': 'Item not found.'}, status=404)

    except Exception as e:
        # Log the exception for debugging
        logger.exception(f"Error occurred while deleting item {item_id}: {str(e)}")
        return JsonResponse({'error': str(e)}, status=500)

    # If the request is not POST, return a method error
    return JsonResponse({'error': 'Invalid request method.'}, status=400)



field_labels_rsp = {
    "finyr": "Financial Year",
    "rstype": "Rolling Stock Type",
    "allocation": "Allocation",
    "department.MAVDEPTNAME": "Department",
    "division": "Division",
    "railway": "Railway",
    "category": "Category",
    "itemdesc": "Item Description",
    "itemqty": "Item Quantity",
    "itemunit": "Item Unit",
    "location": "Location",
    "consignee": "Consignee",
    "basiccost": "Basic Cost / Unit (in Rupees)",
    "gst": "GST / Unit (in %)",
    "basic_v": "Rate Inclusive GST",
    "enhm": "Contigency Charges (in %)",
    "cont_v": "Rate Including Contigency",
    "dandgcharges": "Establishment Charges (In %)",
    "sports": "Sports Development Charges (In %)",
    "costperunit": "Total Cost / Unit (in Rupees)",
    "totalcost": "Total Cost (in Rupees)",
    "outlay": "Outlay proposed for the proposed Financial Year (in Rupees)",
    "vetted_by": "Vetted By",
    "vetted_on": "Vetted On",
    "vetted_qty": "Vetted Quantity",
    "vetted_cost": "Vetted Cost",
    "remarks": "Remarks",
    "justification": "Justification",
    "ror": "Rate of Return (ROR)% :-",
    "rorrem": "Rate of Return remarks",
    "title": "Attachement Title",
    "forloop.counter": "Sl. No.",
    "trans_id": "Refrence No.",
    "date": "Date and Time",
    "by_user_id__MAV_userdesig": "By Officer",
    "to_user_id__MAV_userdesig": "To Officer",
    "status_id__status_name": "Status",
    "attachement": "Attachement No."
}


def transform_value_rsp(field, value, image_list):  
    encrpt = encryption_decription()
    if value is None:
        return "-"

    if field == "remarks":
        try:
            return encrpt.decryptWithAesEinspect(value)
        except:
            return value
    elif field == "justification":
        try:
            return encrpt.decryptWithAesEinspect(value)
        except:
            return value
    elif field == "doc":
        print(value,',')
        try:
            index = image_list.index(value.strip())
        except ValueError:
            index = -1
        if index !=  -1:
            return f"Attachement-{index+1}"
        else:
            return value
    
    
    
    else:
        return value

def show_changes_rsp(prslno, image_list, attac_count):
    print(image_list)
    from .models import mem_rspproposal_version
    
    records = mem_rspproposal_version.objects.filter(prslno=prslno)

    all_changes = []
    missing_labels = set()

    json_fields = [
        "prsln_data",
        "prsln_attach_data"
    ]

    actual_data = []
    not_present_image = []
    for record in records:
        all_changes = []
        for field in json_fields:
            
            data = getattr(record, field, None)
            if not data:
                continue

            for change in data:
                changed_data = change.get("changed_data", {})

                if field == "prsln_attach_data" and isinstance(changed_data, list):
                    # Group by MANCPCODE
                    grouped = {}
                    fields_set = set()
                    for item in changed_data:
                        print(item)
                        
                        fld = item.get("field")
                        if fld == 'attachments':
                            print(item['present'])
                            prev = '-'
                            present = transform_value_rsp('doc', item['present'], image_list)
                            
                            grouped['Upload Doc']=[prev,present]
                    if len(grouped) > 0:
                        change["changed_data"] = grouped
                
                
                else:
                    # Normal changed_data dict (key: [prev, present])
                    if isinstance(changed_data, dict):
                        transformed_data = {}
                        for k, v in changed_data.items():
                            if not isinstance(v, (list, tuple)) or len(v) != 2:
                                transformed_data[k] = v
                                continue
                            prev, present = v
                            if isinstance(prev, str) and prev.startswith("images/"):
                                not_present_image.append(prev)
                            
                            prev = transform_value_rsp(k, prev, image_list)
                            present = transform_value_rsp(k, present, image_list)
                            try:
                                if isinstance(prev, str) and prev.startswith("Attachement-"):
                                    not_present_image.pop()
                            except:
                                pass
                            
                            if prev == 'RATEREFERENCE':
                                
                                prev = f'Attachement-{attac_count}'
                                attac_count += 1
                            if k not in field_labels_rsp:
                                missing_labels.add(k)
                            if field_labels_rsp.get(k, k) in ['fileinitiatedby','filewith']:
                                continue
                            transformed_data[field_labels_rsp.get(k, k)] = [prev, present]
                        change["changed_data"] = transformed_data

                all_changes.append(change)
        try:
            all_changes = sorted(all_changes, key=lambda x: datetime.strptime(x['date'], '%d-%m-%Y %H:%M:%S'))
        except:
            pass
        actual_data.append({
            'data':all_changes, 
            'revision': record.version,
            'desig': record.revised_by.MAV_userdesig
        })
    
    context = {
        "actual_data": actual_data,
        "actual_data_len": len(actual_data),
    }
    print(missing_labels)
    return actual_data, not_present_image


    


