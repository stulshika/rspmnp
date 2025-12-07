from django.shortcuts import render
from django.http import  JsonResponse
import json
from django.db import transaction
import base64 
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad,unpad
from django.db.models import Q, Exists, OuterRef, F, Subquery, Case, When, Max, Count, Window
from collections import deque
from django.db.models import Value, CharField
from django.db.models.functions import RowNumber

####  Should be changed according to application
from mnpapp.models import *

## variable to set to use with other applications of python 
# designation = list(MEM_usersn.objects.filter().values('MAV_userdesig','MAV_username').order_by('MAV_userdesig'))

class message_settings:
    user_table = 'MEM_usersn'  # Table name of the user (string)
    # Column names from the user table to display in compose/forward message.
    # The first column will be used for saving and must be unique, and the rest will be shown as:
    # First name of the list followed by all items except the first one, separated by the specified separator.
    user_column = ['MAV_userdesig', 'MAV_username','MAV_userid'] 
    user_condition = {'is_active': True}  # Conditions for filtering the user table (dictionary)
    user_order = ['MAV_userdesig']  # Columns to set the order; prepend '-' for descending order (list)
    pk = 'MAV_userid'  # Column name to check sender data in the message table (string)
    separator = '/'  # Separator used to separate values in the output


    # Below is used for message type. If type is necessary, 
    # provide the details below; otherwise, set type_table to None.
    type_table = 'workflow_activity'  # Table name of the message type (string)
    type_column = 'activity_name'  # Column name of the message type table to display in compose/forward message (string)
    type_condition = {'del_flag' : False, 'can_initiate' : True}  # Conditions for filtering the message type table (dictionary)
    type_order = ['activity_name']  # Columns to set the order; prepend '-' for descending order (list)

    def sender_details(this,request):
        tbl_name = globals() [this.user_table]
        col_name = (this.user_column)[0]
        pk = this.pk
        args_dict = { pk : request.user.pk}
        by_user_det = list(tbl_name.objects.filter(**args_dict).values(col_name))[0][col_name]
        return by_user_det

class encrypt_decript:
    def encryptWithAesEinspect(self,data):
        key = 'AAAAAAAAAAAAAAAA'
        iv =  'BBBBBBBBBBBBBBBB'.encode('utf-8')
        data= pad(data.encode(),16)
        cipher = AES.new(key.encode('utf-8'),AES.MODE_CBC,iv)
        encrypted = base64.b64encode(cipher.encrypt(data))
        return encrypted.decode("utf-8", "ignore")

    def decryptWithAesEinspect(self,enc):
        key = 'AAAAAAAAAAAAAAAA'
        iv =  'BBBBBBBBBBBBBBBB'.encode('utf-8')
        enc = base64.b64decode(enc)
        cipher = AES.new(key.encode('utf-8'), AES.MODE_CBC, iv)
        decrypted = unpad(cipher.decrypt(enc),16)
        return decrypted.decode("utf-8", "ignore")
  
############  message center

def custom_filter_msg(filter_func, iterable):
    if isinstance(iterable, (list, tuple)):
        iterable = iter(iterable)
    
    class FilterIterator:
        def __iter__(self):
            return self
        
        def __next__(self):
            while True:
                item = next(iterable)
                if filter_func(item):
                    return item
    
    return FilterIterator()


@transaction.atomic
def mail_server(request):
    ms = message_settings()
    ed = encrypt_decript()
    import datetime
    gap = 20
    own_desig = ms.sender_details(request)
    if request.method == 'POST' and request.is_ajax():
        ajax_type = request.POST.get('ajax_type')
        
        if ajax_type == 'send_message': 
            activity_name = request.POST.get('activity_name')
            subject = request.POST.get('subject')
            recipient_name = request.POST.getlist('recipient_name')
            message_text = request.POST.get('message_text')
            try:
                file = request.FILES['file']
            except:
                file = None

            curr_date = datetime.datetime.now()
            curr_time = curr_date.time()
            by_user_det = ms.sender_details(request)
            msg_id = workflow_message_center.objects.create(workflow_id = activity_name, 
                                                   subject = subject,
                                                   by_user = str(by_user_det),
                                                   sender = True,
                                                   doc = file,
                                                   date = curr_date,
                                                   time = curr_time,
                                                   remarks = message_text)
            recipient_name = recipient_name[0].split(',')
            for i in recipient_name:
                
                workflow_message_center_forward.objects.create(
                    msg_id = msg_id,
                    to_user = i)
            #print(activity_name,subject,recipient_name,message_text,file)
            return JsonResponse('', safe = False)
        
        if ajax_type == 'send_reply': 
            flag = request.POST.get('flag')
            msg_id = request.POST.get('msg_id')
            data = list(workflow_message_center.objects.filter(msg_id = msg_id).values())
            subject = None
            activity_name = None
            if len(data) > 0:
                activity_name = data[0]['workflow_id']
                subject = data[0]['subject']
            recipient_name = request.POST.getlist('recipient_name')
            message_text = request.POST.get('message_text')
            try:
                file = request.FILES['file']
            except:
                file = None

            curr_date = datetime.datetime.now()
            curr_time = curr_date.time()
            lst = []
            lst = get_sender_id(msg_id, lst)
            lst.append(msg_id)
            outbox = workflow_message_center.objects.filter(del_flag = False, by_user = ms.sender_details(request), msg_id__in = lst).count()
            if outbox > 0:
                outbox = False
            else:
                outbox = True
            
            msg_id = workflow_message_center.objects.create(
                                                    workflow_id = activity_name, 
                                                   subject = subject,
                                                   by_user = ms.sender_details(request),
                                                   sender = True,
                                                   doc = file,
                                                   date = curr_date,
                                                   time = curr_time,
                                                   remarks = message_text,
                                                   type = int(flag),
                                                   sender_id_id = int(msg_id),
                                                   outbox = outbox)
            recipient_name = recipient_name[0].split(',')
            for i in recipient_name:
                lst = []
                st_id = get_starting_id(msg_id.sender_id_id)
                lst = get_sender_id(st_id,[])
                lst.append(st_id)
                inbox = workflow_message_center_forward.objects.filter(del_flag = False, to_user = i, msg_id__in = lst).count()
                if inbox > 0:
                    inbox = False
                else:
                    inbox = True
                workflow_message_center_forward.objects.create(
                    msg_id = msg_id,
                    to_user = i,
                    inbox = inbox)
            
            #print(activity_name,subject,recipient_name,message_text,file)
            return JsonResponse('', safe = False)
        
        if ajax_type == 'delete_message': 
            
            msg_id = request.POST.get('msg_id').split(',')
            delete_type = request.POST.get('delete_type')
            if delete_type == 'ALL':
                for i in msg_id:
                    st_id = get_starting_id(int(i))
                    lst1 = get_sender_id(st_id,[])
                    lst1.append(st_id)
                    workflow_message_center.objects.filter(by_user = ms.sender_details(request),
                        msg_id__in = lst1).update(del_flag = True)
                                                            
                    workflow_message_center_forward.objects.filter(to_user = ms.sender_details(request),
                        msg_id__in = lst1).update(del_flag = True)
                                                            
            return JsonResponse('', safe = False)
        
        if ajax_type == 'restore_message':
            msg_id = request.POST.get('msg_id').split(',')
            delete_type = request.POST.get('delete_type')
            if delete_type == 'ALL':
                for i in msg_id:
                    st_id = get_starting_id(int(i))
                    lst1 = get_sender_id(st_id,[])
                    lst1.append(st_id)
                    workflow_message_center.objects.filter(by_user = ms.sender_details(request),
                        msg_id__in = lst1).update(del_flag = False)
                                                            
                    workflow_message_center_forward.objects.filter(to_user = ms.sender_details(request),
                        msg_id__in = lst1).update(del_flag = False)
                                                            
            return JsonResponse('', safe = False)
        
        if ajax_type == 'mark_read': 
            
            msg_id = request.POST.get('msg_id').split(',')
            read_type = request.POST.get('read_type')
            if read_type == 'ALL':
                for i in msg_id:
                    st_id = get_starting_id(int(i))
                    lst1 = get_sender_id(st_id,[])
                    lst1.append(st_id)
                    workflow_message_center.objects.filter(by_user = ms.sender_details(request),
                        msg_id__in = lst1).update(read_flag = True)
                                                            
                    workflow_message_center_forward.objects.filter(to_user = ms.sender_details(request),
                        msg_id__in = lst1).update(read_flag = True)
            
            else:
                for i in msg_id:
                    st_id = get_starting_id(int(i))
                    lst1 = get_sender_id(st_id,[])
                    lst1.append(st_id)
                    workflow_message_center.objects.filter(by_user = ms.sender_details(request),
                        msg_id__in = lst1).update(read_flag = True)
                                                            
                    workflow_message_center_forward.objects.filter(to_user = ms.sender_details(request),
                        msg_id__in = lst1).update(read_flag = True)
                                                                 
            return JsonResponse('', safe = False)
        
        if ajax_type == 'mark_unread': 
            
            msg_id = request.POST.get('msg_id').split(',')
            read_type = request.POST.get('read_type')
            if read_type == 'ALL':
                for i in msg_id:
                    st_id = get_starting_id(int(i))
                    lst1 = get_sender_id(st_id,[])
                    lst1.append(st_id)
                    workflow_message_center.objects.filter(by_user = ms.sender_details(request),
                        msg_id__in = lst1).update(read_flag = False)
                                                            
                    workflow_message_center_forward.objects.filter(to_user = ms.sender_details(request),
                        msg_id__in = lst1).update(read_flag = False)

            else:
                for i in msg_id:
                    st_id = get_starting_id(int(i))
                    lst1 = get_sender_id(st_id,[])
                    lst1.append(st_id)
                    workflow_message_center.objects.filter(by_user = ms.sender_details(request),
                        msg_id__in = lst1).update(read_flag = False)
                                                            
                    workflow_message_center_forward.objects.filter(to_user = ms.sender_details(request),
                        msg_id__in = lst1).update(read_flag = False)
                                                             
            return JsonResponse('', safe = False)
        
        if ajax_type == 'set_important': 
            
            msg_id = request.POST.get('msg_id')
            read_type = request.POST.get('read_type')
            if read_type == 'ALL':
                st_id = get_starting_id(int(msg_id))
                lst1 = get_sender_id(st_id,[])
                lst1.append(st_id)
                if workflow_message_center.objects.filter(by_user = ms.sender_details(request),
                    msg_id__in = lst1, imp_flag = True).exists():
                    workflow_message_center.objects.filter(by_user = ms.sender_details(request),
                        msg_id__in = lst1).update(imp_flag = False)
                else:
                    workflow_message_center.objects.filter(by_user = ms.sender_details(request),
                        msg_id = msg_id).update(imp_flag = True)

                if  workflow_message_center_forward.objects.filter(to_user = ms.sender_details(request),
                    msg_id__in = lst1, imp_flag = True).exists():                            
                    workflow_message_center_forward.objects.filter(to_user = ms.sender_details(request),
                        msg_id__in = lst1).update(imp_flag = False)
                else:
                    workflow_message_center_forward.objects.filter(to_user = ms.sender_details(request),
                        msg_id = msg_id).update(imp_flag = True)
                
            else:
                if workflow_message_center.objects.filter(by_user = ms.sender_details(request),
                    msg_id = msg_id, imp_flag = False).exists():
                    workflow_message_center.objects.filter(by_user = ms.sender_details(request),
                        msg_id = msg_id).update(imp_flag = True)
                else:
                    workflow_message_center.objects.filter(by_user = ms.sender_details(request),
                        msg_id = msg_id).update(imp_flag = False)

                if  workflow_message_center_forward.objects.filter(to_user = ms.sender_details(request),
                    msg_id = msg_id, imp_flag = False).exists():                            
                    workflow_message_center_forward.objects.filter(to_user = ms.sender_details(request),
                        msg_id = msg_id).update(imp_flag = True)
                else:
                    workflow_message_center_forward.objects.filter(to_user = ms.sender_details(request),
                        msg_id = msg_id).update(imp_flag = False)
                                                            
            return JsonResponse('', safe = False)
        
        if ajax_type == 'set_star': 
            
            msg_id = request.POST.get('msg_id')
            read_type = request.POST.get('read_type')
            if read_type == 'ALL':
                st_id = get_starting_id(int(msg_id))
                lst1 = get_sender_id(st_id,[])
                lst1.append(st_id)
                if workflow_message_center.objects.filter(by_user = ms.sender_details(request),
                    msg_id__in = lst1, star_flag = True).exists():
                    workflow_message_center.objects.filter(by_user = ms.sender_details(request),
                        msg_id__in = lst1).update(star_flag = False)
                else:
                    workflow_message_center.objects.filter(by_user = ms.sender_details(request),
                        msg_id = msg_id).update(star_flag = True)

                if  workflow_message_center_forward.objects.filter(to_user = ms.sender_details(request),
                    msg_id__in = lst1, star_flag = True).exists():                            
                    workflow_message_center_forward.objects.filter(to_user = ms.sender_details(request),
                        msg_id__in = lst1).update(star_flag = False)
                else:
                    workflow_message_center_forward.objects.filter(to_user = ms.sender_details(request),
                        msg_id = msg_id).update(star_flag = True)
                
            else:
                if workflow_message_center.objects.filter(by_user = ms.sender_details(request),
                    msg_id = msg_id, star_flag = False).exists():
                    workflow_message_center.objects.filter(by_user = ms.sender_details(request),
                        msg_id = msg_id).update(star_flag = True)
                else:
                    workflow_message_center.objects.filter(by_user = ms.sender_details(request),
                        msg_id = msg_id).update(star_flag = False)

                if  workflow_message_center_forward.objects.filter(to_user = ms.sender_details(request),
                    msg_id = msg_id, star_flag = False).exists():                            
                    workflow_message_center_forward.objects.filter(to_user = ms.sender_details(request),
                        msg_id = msg_id).update(star_flag = True)
                else:
                    workflow_message_center_forward.objects.filter(to_user = ms.sender_details(request),
                        msg_id = msg_id).update(star_flag = False)
                                                            
            return JsonResponse('', safe = False)
        
        if ajax_type == 'msg_details':
            msg_id = request.POST.get('msg_id')
            msg_type = request.POST.get('msg_type')
            st_id = get_starting_id(msg_id)
            # lst1 = get_msg_id(st_id,[])
            # print(lst1)
            lst1 = get_sender_id(st_id,[])
            lst1.append(st_id)
            # lst1.extend(lst2)
            if(len(lst1)==0):
                lst1 = [msg_id]
            sent = list(workflow_message_center.objects.filter((Q(msg_id__in = lst1) | Q(sender_id__in = lst1)),
                                                                   (Q(workflow_message_center_forward__to_user = ms.sender_details(request))|Q(by_user = ms.sender_details(request))),
                                                                    # del_flag = False,
                                                                    ).values(
                    'msg_id',
                    'subject',
                    'workflow_id',
                    'date',
                    'time',
                    'read_flag',
                    'star_flag',
                    'del_flag',
                    'imp_flag',
                    'doc',
                    'remarks',
                    'by_user',
                    ).order_by('msg_id','-date','-time').distinct())
            
            msg = workflow_message_center_forward.objects.filter(
                msg_id__in = [ i['msg_id'] for i in sent]
                ).values('to_user','msg_id')
            mapping = {}
            [mapping.setdefault(insp['msg_id'], []).append(insp['to_user']) for insp in msg]
            for i in sent:
                date = i['date'].strftime('%d-%m-%y')
                time = i['time'].strftime('%H:%M')
                to = mapping.get(i['msg_id'],[])
                to_user_id = list(workflow_message_center_forward.objects.exclude(to_user = ms.sender_details(request)).filter(msg_id = i['msg_id']).values_list('to_user' , flat = True))
                if len(to_user_id):
                    to_user_id = (','.join([str(i) for i in to_user_id]))
                else:
                    to_user_id = ''
                to_count = len(to)
                to = (','.join(to))
                subject = i['subject']
                try:
                    msg = ed.decryptWithAesEinspect(i['remarks'])
                except:
                    msg = i['remarks']

                flag_inbox = list(workflow_message_center_forward.objects.filter(msg_id = i['msg_id'], to_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                flag_outbox = list(workflow_message_center.objects.filter(msg_id = i['msg_id'], by_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                
                flag_inbox = flag_inbox + flag_outbox
                
                i['star_flag'] = any(item['star_flag'] for item in flag_inbox)
                i['imp_flag'] = any(item['imp_flag'] for item in flag_inbox)

                i.update({'remarks':msg,'date' : date, 'time' : time, 'to' : to,'subject':subject, 'to_count':to_count,'to_user_id':to_user_id, 'by_user_id' : i['by_user']})
            
            # if msg_type == 'sent':
            workflow_message_center.objects.filter(msg_id__in = lst1, by_user = ms.sender_details(request)).update(read_flag = True)
            # elif msg_type == 'inbox':
            workflow_message_center_forward.objects.filter(msg_id__in = lst1, to_user = ms.sender_details(request)).update(read_flag = True)
            context = {
                'sent':sent,
            }
            return JsonResponse(context, safe = False)

        if ajax_type == 'inbox':
            gap = int(request.POST.get('gap'))
            start = int(request.POST.get('start'))
            end = start + gap
            sent = list(workflow_message_center.objects.filter(
                msg_id__in = workflow_message_center_forward.objects.filter(del_flag=False, to_user = ms.sender_details(request), inbox = True).values('msg_id')).values(
                'msg_id',
                'subject',
                'workflow_id',
                'date',
                'time',
                'read_flag',
                'star_flag',
                'del_flag',
                'imp_flag',
                'sender_id',
                'by_user'
                ).order_by('-date','-time'))
            # sender_id = [ i['sender_id'] for i in sent]
            # distinct_sender_id = list(set(sender_id))
            # remove_msg_id = []
            # for i in distinct_sender_id:
            #     if i != None:
            #         msg_id = list(custom_filter_msg(lambda x: (x['sender_id'] == i or x['msg_id'] == i), sent))[1:]
            #         for j in msg_id:
            #             remove_msg_id.append(j['msg_id'])
            # remove_msg_id = list(set(remove_msg_id))
            # sent = [d for d in sent if d.get('msg_id') not in remove_msg_id]
            total = len(sent)
            sent = sent[start:end]
            for i in sent:
                to = [i['by_user']]
                act_msg_id = i['msg_id']
                st_id = get_starting_id(act_msg_id)
                lst = get_sender_id(st_id,[])
                lst.append(st_id)
                count = ''
                if len(lst)>0:
                    try:
                        lst.remove(int(i['msg_id']))
                    except:
                        pass
                    msg2 = list(workflow_message_center_forward.objects.filter(
                    (Q(to_user = ms.sender_details(request)) | Q(msg_id_id__by_user = ms.sender_details(request))), msg_id__in = lst
                    ).values('to_user','msg_id').order_by('-msg_id').distinct())
                    
                    if len(msg2)>0:
                        act_msg_id = msg2[0]['msg_id']
                    distinct_msg_id = set(i['msg_id'] for i in msg2)
                    count = len(distinct_msg_id) + 1
                    msg2 = [i['to_user'] for i in msg2]
                    to = [i for i in msg2 if i not in to] + to 
                
                to = list(set(to))
                to = move_designation_to_end(to, ms.sender_details(request))
                to = ','.join(to)
                if count == 1:
                    count = ''
                if len(to) > 20:
                    to = (to)[:20] + '... ' + str(count)
                else:
                    to = (to) + ' ' + str(count)
                date = i['date'].strftime('%d-%m-%y')
                time = i['time'].strftime('%H:%M')
                if act_msg_id < i['msg_id']:
                    act_msg_id = i['msg_id']

                # i['read_flag'] = False
                # i['star_flag'] = False
                # i['del_flag'] = False
                # i['imp_flag'] = False
                lst.append(i['msg_id'])
                lst.sort()
                flag_inbox = list(workflow_message_center_forward.objects.filter(msg_id__in = lst, to_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                flag_outbox = list(workflow_message_center.objects.filter(msg_id__in = lst, by_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                if len(flag_inbox) > 0:
                    i['read_flag'] = flag_inbox[0]['read_flag'] 
                flag_inbox = flag_inbox + flag_outbox
                
                i['star_flag'] = any(item['star_flag'] for item in flag_inbox)
                i['del_flag'] = any(item['del_flag'] for item in flag_inbox)
                i['imp_flag'] = any(item['imp_flag'] for item in flag_inbox)

                
                #to = i['by_user'][:20]
                
                subject = i['subject'][:50]
                i.update({'date' : date, 'time' : time, 'to' : to,'subject':subject, 'suffix' : 'From: '})
            
            if end > total:
                end = total
            context = {
                'start':start,
                'end':end,
                'sent':sent,
                'total':total,
                'gap':gap
            }

            return JsonResponse(context, safe = False)

        if ajax_type == 'sent':
            gap = int(request.POST.get('gap'))
            start = int(request.POST.get('start'))
            end = start + gap
            sent = list(workflow_message_center.objects.exclude(type = 2).filter(
                del_flag = False, by_user = ms.sender_details(request), outbox = True).values(
                'msg_id',
                'subject',
                'workflow_id',
                'date',
                'time',
                'read_flag',
                'star_flag',
                'del_flag',
                'imp_flag'
                ).order_by('-date','-time'))
            total = len(sent)
            sent = sent[start:end]
            msg = workflow_message_center_forward.objects.filter(
                msg_id__in = [ i['msg_id'] for i in sent]
                ).values('to_user','msg_id')
            mapping = {}
            [mapping.setdefault(insp['msg_id'], []).append(insp['to_user']) for insp in msg]
            for i in sent:
                date = i['date'].strftime('%d-%m-%y')
                time = i['time'].strftime('%H:%M')
                to = mapping.get(i['msg_id'],[])
                # lst = []
                # lst = get_sender_id(i['msg_id'], lst)
                # lst.append(i['msg_id'])
                st_id = get_starting_id(i['msg_id'])
                lst = get_sender_id(st_id,[])
                lst.append(st_id)
                count = ''
                if len(lst)>0:
                    try:
                        lst.remove(int(i['msg_id']))
                    except:
                        pass
                    msg2 = list(workflow_message_center_forward.objects.filter(
                    (Q(to_user = ms.sender_details(request)) | Q(msg_id_id__by_user = ms.sender_details(request))), msg_id__in = lst
                    ).values('to_user','msg_id').order_by('-msg_id').distinct())
                    distinct_msg_id = set(i['msg_id'] for i in msg2)
                    
                    count = len(distinct_msg_id) + 1
                    msg2 = [i['to_user'] for i in msg2]
                    to = [i for i in msg2 if i not in to] + to 
                to = list(set(to))
                to = move_designation_to_end(to, ms.sender_details(request))
                to = ','.join(to)
                if count == 1:
                    count = ''
                if len(to) > 20:
                    to = (to)[:20] + '... ' + str(count)
                else:
                    to = (to) + ' ' + str(count)
                
                i['star_flag'] = False
                i['del_flag'] = False
                i['imp_flag'] = False
                lst.append(i['msg_id'])
                lst.sort()
                flag_inbox = list(workflow_message_center_forward.objects.filter(msg_id__in = lst, to_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                flag_outbox = list(workflow_message_center.objects.filter(msg_id__in = lst, by_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                if len(flag_inbox) > 0:
                    i['read_flag'] = flag_inbox[0]['read_flag'] 
                # else:
                #     i['read_flag'] = False
                flag_inbox = flag_inbox + flag_outbox
                
                i['star_flag'] = any(item['star_flag'] for item in flag_inbox)
                i['del_flag'] = any(item['del_flag'] for item in flag_inbox)
                i['imp_flag'] = any(item['imp_flag'] for item in flag_inbox)

                subject = i['subject'][:50]
                i.update({'date' : date, 'time' : time, 'to' : to,'subject':subject,  'suffix' : 'To: '})
            
            if end > total:
                end = total
            context = {
                'start':start,
                'end':end,
                'sent':sent,
                'total':total,
                'gap':gap
            }
            return JsonResponse(context, safe = False)

        if ajax_type == 'starred':
            gap = int(request.POST.get('gap'))
            start = int(request.POST.get('start'))
            end = start + gap

            starred_msg_ids = set(workflow_message_center.objects.filter(
                Q(by_user=ms.sender_details(request), star_flag=True, del_flag=False) | 
                Exists(
                    workflow_message_center_forward.objects.filter(
                        msg_id=OuterRef('msg_id'),to_user = ms.sender_details(request),
                        star_flag=True,
                        del_flag=False
                    )
                )
            ).values_list('msg_id', flat=True))
            to_remove = []
            for i in starred_msg_ids:  # Convert to list to avoid modifying the set while iterating
                if i not in to_remove:
                    st_id = get_starting_id(i)  # Get the starting ID for the current message ID
                    lst = get_sender_id(st_id, [])  # Get the sender IDs based on the starting ID
                    for j in lst:
                        if j in starred_msg_ids and j != i:
                            to_remove.append(j)

            difference = list(starred_msg_ids - set(to_remove))
            sent = list(workflow_message_center.objects.filter(
                msg_id__in = difference).values(
                'msg_id',
                'subject',
                'workflow_id',
                'date',
                'time',
                'read_flag',
                'star_flag',
                'del_flag',
                'imp_flag',
                'sender_id',
                'by_user'
                ).order_by('-date','-time'))
            
            # sender_id = [ i['sender_id'] for i in sent]
            # distinct_sender_id = list(set(sender_id))
            # remove_msg_id = []
            # for i in distinct_sender_id:
            #     if i != None:
            #         msg_id = list(custom_filter_msg(lambda x: (x['sender_id'] == i or x['msg_id'] == i), sent))[1:]
            #         for j in msg_id:
            #             remove_msg_id.append(j['msg_id'])
            # remove_msg_id = list(set(remove_msg_id))
            # sent = [d for d in sent if d.get('msg_id') not in remove_msg_id]
            total = len(sent)
            sent = sent[start:end]

            for i in sent:
                to = [i['by_user']]
                act_msg_id = i['msg_id']
                st_id = get_starting_id(act_msg_id)
                lst = get_sender_id(st_id,[])
                lst.append(st_id)
                count = ''
                if len(lst)>0:
                    try:
                        lst.remove(int(i['msg_id']))
                    except:
                        pass
                    msg2 = list(workflow_message_center_forward.objects.filter(
                    (Q(to_user = ms.sender_details(request)) | Q(msg_id_id__by_user = ms.sender_details(request))), msg_id__in = lst
                    ).values('to_user','msg_id').order_by('-msg_id').distinct())
                    
                    if len(msg2)>0:
                        act_msg_id = msg2[0]['msg_id']
                    distinct_msg_id = set(i['msg_id'] for i in msg2)
                    count = len(distinct_msg_id) + 1
                    msg2 = [i['to_user'] for i in msg2]
                    to = [i for i in msg2 if i not in to] + to 
                
                to = list(set(to))
                to = move_designation_to_end(to, ms.sender_details(request))
                to = ','.join(to)
                if count == 1:
                    count = ''
                if len(to) > 20:
                    to = (to)[:20] + '... ' + str(count)
                else:
                    to = (to) + ' ' + str(count)
                date = i['date'].strftime('%d-%m-%y')
                time = i['time'].strftime('%H:%M')
                if act_msg_id < i['msg_id']:
                    act_msg_id = i['msg_id']
                lst.append(i['msg_id'])
                lst.sort()
                flag_inbox = list(workflow_message_center_forward.objects.filter(msg_id__in = lst, to_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                flag_outbox = list(workflow_message_center.objects.filter(msg_id__in = lst, by_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                if len(flag_inbox) > 0:
                    i['read_flag'] = flag_inbox[0]['read_flag'] 
                flag_inbox = flag_inbox + flag_outbox
                
                i['star_flag'] = any(item['star_flag'] for item in flag_inbox)
                i['del_flag'] = any(item['del_flag'] for item in flag_inbox)
                i['imp_flag'] = any(item['imp_flag'] for item in flag_inbox)

                
                #to = i['by_user'][:20]
                
                subject = i['subject'][:50]
                i.update({'date' : date, 'time' : time, 'to' : to,'subject':subject, 'suffix' : 'From: '})
            
            if end > total:
                end = total
            context = {
                'start':start,
                'end':end,
                'sent':sent,
                'total':total,
                'gap':gap
            }

            return JsonResponse(context, safe = False)

        if ajax_type == 'important':
            gap = int(request.POST.get('gap'))
            start = int(request.POST.get('start'))
            end = start + gap

            starred_msg_ids = set(workflow_message_center.objects.filter(
                Q(by_user=ms.sender_details(request), imp_flag=True, del_flag=False) | 
                Exists(
                    workflow_message_center_forward.objects.filter(
                        msg_id=OuterRef('msg_id'),to_user = ms.sender_details(request),
                        imp_flag=True,
                        del_flag=False
                    )
                )
            ).values_list('msg_id', flat=True))
            to_remove = []
            for i in starred_msg_ids:  # Convert to list to avoid modifying the set while iterating
                if i not in to_remove:
                    st_id = get_starting_id(i)  # Get the starting ID for the current message ID
                    lst = get_sender_id(st_id, [])  # Get the sender IDs based on the starting ID
                    for j in lst:
                        if j in starred_msg_ids and j != i:
                            to_remove.append(j)

            difference = list(starred_msg_ids - set(to_remove))
            sent = list(workflow_message_center.objects.filter(
                msg_id__in = difference).values(
                'msg_id',
                'subject',
                'workflow_id',
                'date',
                'time',
                'read_flag',
                'star_flag',
                'del_flag',
                'imp_flag',
                'sender_id',
                'by_user'
                ).order_by('-date','-time'))
            # sender_id = [ i['sender_id'] for i in sent]
            # distinct_sender_id = list(set(sender_id))
            # remove_msg_id = []
            # for i in distinct_sender_id:
            #     if i != None:
            #         msg_id = list(custom_filter_msg(lambda x: (x['sender_id'] == i or x['msg_id'] == i), sent))[1:]
            #         for j in msg_id:
            #             remove_msg_id.append(j['msg_id'])
            # remove_msg_id = list(set(remove_msg_id))
            # sent = [d for d in sent if d.get('msg_id') not in remove_msg_id]
            total = len(sent)
            sent = sent[start:end]

            for i in sent:
                to = [i['by_user']]
                act_msg_id = i['msg_id']
                st_id = get_starting_id(act_msg_id)
                lst = get_sender_id(st_id,[])
                lst.append(st_id)
                count = ''
                if len(lst)>0:
                    try:
                        lst.remove(int(i['msg_id']))
                    except:
                        pass
                    msg2 = list(workflow_message_center_forward.objects.filter(
                    (Q(to_user = ms.sender_details(request)) | Q(msg_id_id__by_user = ms.sender_details(request))), msg_id__in = lst
                    ).values('to_user','msg_id').order_by('-msg_id').distinct())
                    
                    if len(msg2)>0:
                        act_msg_id = msg2[0]['msg_id']
                    distinct_msg_id = set(i['msg_id'] for i in msg2)
                    count = len(distinct_msg_id) + 1
                    msg2 = [i['to_user'] for i in msg2]
                    to = [i for i in msg2 if i not in to] + to 
                
                to = list(set(to))
                to = move_designation_to_end(to, ms.sender_details(request))
                to = ','.join(to)
                if count == 1:
                    count = ''
                if len(to) > 20:
                    to = (to)[:20] + '... ' + str(count)
                else:
                    to = (to) + ' ' + str(count)
                date = i['date'].strftime('%d-%m-%y')
                time = i['time'].strftime('%H:%M')
                if act_msg_id < i['msg_id']:
                    act_msg_id = i['msg_id']

                lst.append(i['msg_id'])
                lst.sort()
                flag_inbox = list(workflow_message_center_forward.objects.filter(msg_id__in = lst, to_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                flag_outbox = list(workflow_message_center.objects.filter(msg_id__in = lst, by_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                if len(flag_inbox) > 0:
                    i['read_flag'] = flag_inbox[0]['read_flag'] 
                flag_inbox = flag_inbox + flag_outbox
                
                i['star_flag'] = any(item['star_flag'] for item in flag_inbox)
                i['del_flag'] = any(item['del_flag'] for item in flag_inbox)
                i['imp_flag'] = any(item['imp_flag'] for item in flag_inbox)

                
                #to = i['by_user'][:20]
                
                subject = i['subject'][:50]
                i.update({'date' : date, 'time' : time, 'to' : to,'subject':subject, 'suffix' : 'From: '})
            
            if end > total:
                end = total
            context = {
                'start':start,
                'end':end,
                'sent':sent,
                'total':total,
                'gap':gap
            }

            return JsonResponse(context, safe = False)

        if ajax_type == 'trash':
            gap = int(request.POST.get('gap'))
            start = int(request.POST.get('start'))
            end = start + gap

            starred_msg_ids = set(workflow_message_center.objects.filter(
                Q(by_user=ms.sender_details(request), del_flag=True) | 
                Exists(
                    workflow_message_center_forward.objects.filter(
                        msg_id=OuterRef('msg_id'), to_user = ms.sender_details(request),
                        del_flag=True
                    )
                )
            ).values_list('msg_id', flat=True))
            to_remove = []
            for i in starred_msg_ids:  # Convert to list to avoid modifying the set while iterating
                if i not in to_remove:
                    st_id = get_starting_id(i)  # Get the starting ID for the current message ID
                    lst = get_sender_id(st_id, [])  # Get the sender IDs based on the starting ID
                    for j in lst:
                        if j in starred_msg_ids and j != i:
                            to_remove.append(j)

            difference = list(starred_msg_ids - set(to_remove))
            sent = list(workflow_message_center.objects.filter(
                msg_id__in = difference).values(
                'msg_id',
                'subject',
                'workflow_id',
                'date',
                'time',
                'read_flag',
                'star_flag',
                'del_flag',
                'imp_flag',
                'sender_id',
                'by_user'
                ).order_by('-date','-time'))
            # sender_id = [ i['sender_id'] for i in sent]
            # distinct_sender_id = list(set(sender_id))
            # remove_msg_id = []
            # for i in distinct_sender_id:
            #     if i != None:
            #         msg_id = list(custom_filter_msg(lambda x: (x['sender_id'] == i or x['msg_id'] == i), sent))[1:]
            #         for j in msg_id:
            #             remove_msg_id.append(j['msg_id'])
            # remove_msg_id = list(set(remove_msg_id))
            # sent = [d for d in sent if d.get('msg_id') not in remove_msg_id]
            total = len(sent)
            sent = sent[start:end]

            for i in sent:
                to = [i['by_user']]
                act_msg_id = i['msg_id']
                st_id = get_starting_id(act_msg_id)
                lst = get_sender_id(st_id,[])
                lst.append(st_id)
                count = ''
                if len(lst)>0:
                    try:
                        lst.remove(int(i['msg_id']))
                    except:
                        pass
                    msg2 = list(workflow_message_center_forward.objects.filter(
                    (Q(to_user = ms.sender_details(request)) | Q(msg_id_id__by_user = ms.sender_details(request))), msg_id__in = lst
                    ).values('to_user','msg_id').order_by('-msg_id').distinct())
                    
                    if len(msg2)>0:
                        act_msg_id = msg2[0]['msg_id']
                    distinct_msg_id = set(i['msg_id'] for i in msg2)
                    count = len(distinct_msg_id) + 1
                    msg2 = [i['to_user'] for i in msg2]
                    to = [i for i in msg2 if i not in to] + to 
                
                to = list(set(to))
                to = move_designation_to_end(to, ms.sender_details(request))
                to = ','.join(to)
                if count == 1:
                    count = ''
                if len(to) > 20:
                    to = (to)[:20] + '... ' + str(count)
                else:
                    to = (to) + ' ' + str(count)
                date = i['date'].strftime('%d-%m-%y')
                time = i['time'].strftime('%H:%M')
                if act_msg_id < i['msg_id']:
                    act_msg_id = i['msg_id']

                lst.append(i['msg_id'])
                lst.sort()
                flag_inbox = list(workflow_message_center_forward.objects.filter(msg_id__in = lst, to_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                flag_outbox = list(workflow_message_center.objects.filter(msg_id__in = lst, by_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                if len(flag_inbox) > 0:
                    i['read_flag'] = flag_inbox[0]['read_flag'] 
                flag_inbox = flag_inbox + flag_outbox
                
                i['star_flag'] = any(item['star_flag'] for item in flag_inbox)
                i['del_flag'] = any(item['del_flag'] for item in flag_inbox)
                i['imp_flag'] = any(item['imp_flag'] for item in flag_inbox)

                
                #to = i['by_user'][:20]
                
                subject = i['subject'][:50]
                i.update({'date' : date, 'time' : time, 'to' : to,'subject':subject, 'suffix' : 'From: '})
            
            if end > total:
                end = total
            context = {
                'start':start,
                'end':end,
                'sent':sent,
                'total':total,
                'gap':gap
            }

            return JsonResponse(context, safe = False)

        if ajax_type == 'search':
            ajax_type1 = request.POST.get('ajax_type1')
            search_name = request.POST.get('searchName')
            if ajax_type1 == 'inbox':
                gap = int(request.POST.get('gap'))
                start = int(request.POST.get('start'))
                end = start + gap
                sent = list(workflow_message_center.objects.filter(by_user = search_name,
                    msg_id__in = workflow_message_center_forward.objects.filter(del_flag=False, to_user = ms.sender_details(request), inbox = True).values('msg_id')).values(
                    'msg_id',
                    'subject',
                    'workflow_id',
                    'date',
                    'time',
                    'read_flag',
                    'star_flag',
                    'del_flag',
                    'imp_flag',
                    'sender_id',
                    'by_user'
                    ).order_by('-date','-time'))
                
                total = len(sent)
                sent = sent[start:end]
                for i in sent:
                    to = [i['by_user']]
                    act_msg_id = i['msg_id']
                    st_id = get_starting_id(act_msg_id)
                    lst = get_sender_id(st_id,[])
                    lst.append(st_id)
                    count = ''
                    if len(lst)>0:
                        try:
                            lst.remove(int(i['msg_id']))
                        except:
                            pass
                        msg2 = list(workflow_message_center_forward.objects.filter(
                        (Q(to_user = ms.sender_details(request)) | Q(msg_id_id__by_user = ms.sender_details(request))), msg_id__in = lst
                        ).values('to_user','msg_id').order_by('-msg_id').distinct())
                        
                        if len(msg2)>0:
                            act_msg_id = msg2[0]['msg_id']
                        distinct_msg_id = set(i['msg_id'] for i in msg2)
                        count = len(distinct_msg_id) + 1
                        msg2 = [i['to_user'] for i in msg2]
                        to = [i for i in msg2 if i not in to] + to 
                    
                    to = list(set(to))
                    to = move_designation_to_end(to, ms.sender_details(request))
                    to = ','.join(to)
                    if count == 1:
                        count = ''
                    if len(to) > 20:
                        to = (to)[:20] + '... ' + str(count)
                    else:
                        to = (to) + ' ' + str(count)
                    date = i['date'].strftime('%d-%m-%y')
                    time = i['time'].strftime('%H:%M')
                    if act_msg_id < i['msg_id']:
                        act_msg_id = i['msg_id']

                    # i['read_flag'] = False
                    # i['star_flag'] = False
                    # i['del_flag'] = False
                    # i['imp_flag'] = False
                    lst.append(i['msg_id'])
                    lst.sort()
                    flag_inbox = list(workflow_message_center_forward.objects.filter(msg_id__in = lst, to_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                    flag_outbox = list(workflow_message_center.objects.filter(msg_id__in = lst, by_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                    if len(flag_inbox) > 0:
                        i['read_flag'] = flag_inbox[0]['read_flag'] 
                    flag_inbox = flag_inbox + flag_outbox
                    
                    i['star_flag'] = any(item['star_flag'] for item in flag_inbox)
                    i['del_flag'] = any(item['del_flag'] for item in flag_inbox)
                    i['imp_flag'] = any(item['imp_flag'] for item in flag_inbox)

                    
                    #to = i['by_user'][:20]
                    
                    subject = i['subject'][:50]
                    i.update({'date' : date, 'time' : time, 'to' : to,'subject':subject, 'suffix' : 'From: '})
                
                if end > total:
                    end = total
                context = {
                    'start':start,
                    'end':end,
                    'sent':sent,
                    'total':total,
                    'gap':gap
                }

                return JsonResponse(context, safe = False)

            if ajax_type1 == 'sent':
                gap = int(request.POST.get('gap'))
                start = int(request.POST.get('start'))
                end = start + gap
                sent = list(workflow_message_center.objects.exclude(type = 2).filter(
                    del_flag = False, by_user = ms.sender_details(request), outbox = True,workflow_message_center_forward__to_user = search_name).values(
                    'msg_id',
                    'subject',
                    'workflow_id',
                    'date',
                    'time',
                    'read_flag',
                    'star_flag',
                    'del_flag',
                    'imp_flag'
                    ).order_by('-date','-time'))
                total = len(sent)
                sent = sent[start:end]
                msg = workflow_message_center_forward.objects.filter(
                    msg_id__in = [ i['msg_id'] for i in sent]
                    ).values('to_user','msg_id')
                mapping = {}
                [mapping.setdefault(insp['msg_id'], []).append(insp['to_user']) for insp in msg]
                for i in sent:
                    date = i['date'].strftime('%d-%m-%y')
                    time = i['time'].strftime('%H:%M')
                    to = mapping.get(i['msg_id'],[])
                    # lst = []
                    # lst = get_sender_id(i['msg_id'], lst)
                    # lst.append(i['msg_id'])
                    st_id = get_starting_id(i['msg_id'])
                    lst = get_sender_id(st_id,[])
                    lst.append(st_id)
                    count = ''
                    if len(lst)>0:
                        try:
                            lst.remove(int(i['msg_id']))
                        except:
                            pass
                        msg2 = list(workflow_message_center_forward.objects.filter(
                        (Q(to_user = ms.sender_details(request)) | Q(msg_id_id__by_user = ms.sender_details(request))), msg_id__in = lst
                        ).values('to_user','msg_id').order_by('-msg_id').distinct())
                        distinct_msg_id = set(i['msg_id'] for i in msg2)
                        
                        count = len(distinct_msg_id) + 1
                        msg2 = [i['to_user'] for i in msg2]
                        to = [i for i in msg2 if i not in to] + to 
                    to = list(set(to))
                    to = move_designation_to_end(to, ms.sender_details(request))
                    to = ','.join(to)
                    if count == 1:
                        count = ''
                    if len(to) > 20:
                        to = (to)[:20] + '... ' + str(count)
                    else:
                        to = (to) + ' ' + str(count)
                    
                    i['star_flag'] = False
                    i['del_flag'] = False
                    i['imp_flag'] = False
                    lst.append(i['msg_id'])
                    lst.sort()
                    flag_inbox = list(workflow_message_center_forward.objects.filter(msg_id__in = lst, to_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                    flag_outbox = list(workflow_message_center.objects.filter(msg_id__in = lst, by_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                    if len(flag_inbox) > 0:
                        i['read_flag'] = flag_inbox[0]['read_flag'] 
                    # else:
                    #     i['read_flag'] = False
                    flag_inbox = flag_inbox + flag_outbox
                    
                    i['star_flag'] = any(item['star_flag'] for item in flag_inbox)
                    i['del_flag'] = any(item['del_flag'] for item in flag_inbox)
                    i['imp_flag'] = any(item['imp_flag'] for item in flag_inbox)

                    subject = i['subject'][:50]
                    i.update({'date' : date, 'time' : time, 'to' : to,'subject':subject,  'suffix' : 'To: '})
                
                if end > total:
                    end = total
                context = {
                    'start':start,
                    'end':end,
                    'sent':sent,
                    'total':total,
                    'gap':gap
                }
                return JsonResponse(context, safe = False)

            if ajax_type1 == 'starred':
                gap = int(request.POST.get('gap'))
                start = int(request.POST.get('start'))
                end = start + gap

                starred_msg_ids = set(workflow_message_center.objects.filter(
                    Q(by_user=ms.sender_details(request), star_flag=True, del_flag=False, workflow_message_center_forward__to_user = search_name ) | 
                    Exists(
                        workflow_message_center_forward.objects.filter(
                            msg_id=OuterRef('msg_id'), to_user = ms.sender_details(request), msg_id_id__by_user = search_name ,
                            star_flag=True,
                            del_flag=False
                        )
                    )
                ).values_list('msg_id', flat=True))
                to_remove = []
                for i in starred_msg_ids:  # Convert to list to avoid modifying the set while iterating
                    if i not in to_remove:
                        st_id = get_starting_id(i)  # Get the starting ID for the current message ID
                        lst = get_sender_id(st_id, [])  # Get the sender IDs based on the starting ID
                        for j in lst:
                            if j in starred_msg_ids and j != i:
                                to_remove.append(j)

                difference = list(starred_msg_ids - set(to_remove))
                sent = list(workflow_message_center.objects.filter(
                    msg_id__in = difference).values(
                    'msg_id',
                    'subject',
                    'workflow_id',
                    'date',
                    'time',
                    'read_flag',
                    'star_flag',
                    'del_flag',
                    'imp_flag',
                    'sender_id',
                    'by_user'
                    ).order_by('-date','-time'))
                # sender_id = [ i['sender_id'] for i in sent]
                # distinct_sender_id = list(set(sender_id))
                # remove_msg_id = []
                # for i in distinct_sender_id:
                #     if i != None:
                #         msg_id = list(custom_filter_msg(lambda x: (x['sender_id'] == i or x['msg_id'] == i), sent))[1:]
                #         for j in msg_id:
                #             remove_msg_id.append(j['msg_id'])
                # remove_msg_id = list(set(remove_msg_id))
                # sent = [d for d in sent if d.get('msg_id') not in remove_msg_id]
                total = len(sent)
                sent = sent[start:end]

                for i in sent:
                    to = [i['by_user']]
                    act_msg_id = i['msg_id']
                    st_id = get_starting_id(act_msg_id)
                    lst = get_sender_id(st_id,[])
                    lst.append(st_id)
                    count = ''
                    if len(lst)>0:
                        try:
                            lst.remove(int(i['msg_id']))
                        except:
                            pass
                        msg2 = list(workflow_message_center_forward.objects.filter(
                        (Q(to_user = ms.sender_details(request)) | Q(msg_id_id__by_user = ms.sender_details(request))), msg_id__in = lst
                        ).values('to_user','msg_id').order_by('-msg_id').distinct())
                        
                        if len(msg2)>0:
                            act_msg_id = msg2[0]['msg_id']
                        distinct_msg_id = set(i['msg_id'] for i in msg2)
                        count = len(distinct_msg_id) + 1
                        msg2 = [i['to_user'] for i in msg2]
                        to = [i for i in msg2 if i not in to] + to 
                    
                    to = list(set(to))
                    to = move_designation_to_end(to, ms.sender_details(request))
                    to = ','.join(to)
                    if count == 1:
                        count = ''
                    if len(to) > 20:
                        to = (to)[:20] + '... ' + str(count)
                    else:
                        to = (to) + ' ' + str(count)
                    date = i['date'].strftime('%d-%m-%y')
                    time = i['time'].strftime('%H:%M')
                    if act_msg_id < i['msg_id']:
                        act_msg_id = i['msg_id']
                    lst.append(i['msg_id'])
                    lst.sort()
                    flag_inbox = list(workflow_message_center_forward.objects.filter(msg_id__in = lst, to_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                    flag_outbox = list(workflow_message_center.objects.filter(msg_id__in = lst, by_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                    if len(flag_inbox) > 0:
                        i['read_flag'] = flag_inbox[0]['read_flag'] 
                    flag_inbox = flag_inbox + flag_outbox
                    
                    i['star_flag'] = any(item['star_flag'] for item in flag_inbox)
                    i['del_flag'] = any(item['del_flag'] for item in flag_inbox)
                    i['imp_flag'] = any(item['imp_flag'] for item in flag_inbox)

                    
                    #to = i['by_user'][:20]
                    
                    subject = i['subject'][:50]
                    i.update({'date' : date, 'time' : time, 'to' : to,'subject':subject, 'suffix' : 'From: '})
                
                if end > total:
                    end = total
                context = {
                    'start':start,
                    'end':end,
                    'sent':sent,
                    'total':total,
                    'gap':gap
                }

                return JsonResponse(context, safe = False)

            if ajax_type1 == 'important':
                gap = int(request.POST.get('gap'))
                start = int(request.POST.get('start'))
                end = start + gap

                starred_msg_ids = set(workflow_message_center.objects.filter(
                    Q(by_user=ms.sender_details(request), imp_flag=True, del_flag=False,workflow_message_center_forward__to_user = search_name) | 
                    Exists(
                        workflow_message_center_forward.objects.filter(
                            msg_id=OuterRef('msg_id'),to_user = ms.sender_details(request), msg_id_id__by_user = search_name,
                            imp_flag=True,
                            del_flag=False
                        )
                    )
                ).values_list('msg_id', flat=True))
                to_remove = []
                for i in starred_msg_ids:  # Convert to list to avoid modifying the set while iterating
                    if i not in to_remove:
                        st_id = get_starting_id(i)  # Get the starting ID for the current message ID
                        lst = get_sender_id(st_id, [])  # Get the sender IDs based on the starting ID
                        for j in lst:
                            if j in starred_msg_ids and j != i:
                                to_remove.append(j)

                difference = list(starred_msg_ids - set(to_remove))
                sent = list(workflow_message_center.objects.filter(
                    msg_id__in = difference).values(
                    'msg_id',
                    'subject',
                    'workflow_id',
                    'date',
                    'time',
                    'read_flag',
                    'star_flag',
                    'del_flag',
                    'imp_flag',
                    'sender_id',
                    'by_user'
                    ).order_by('-date','-time'))
                # sender_id = [ i['sender_id'] for i in sent]
                # distinct_sender_id = list(set(sender_id))
                # remove_msg_id = []
                # for i in distinct_sender_id:
                #     if i != None:
                #         msg_id = list(custom_filter_msg(lambda x: (x['sender_id'] == i or x['msg_id'] == i), sent))[1:]
                #         for j in msg_id:
                #             remove_msg_id.append(j['msg_id'])
                # remove_msg_id = list(set(remove_msg_id))
                # sent = [d for d in sent if d.get('msg_id') not in remove_msg_id]
                total = len(sent)
                sent = sent[start:end]

                for i in sent:
                    to = [i['by_user']]
                    act_msg_id = i['msg_id']
                    st_id = get_starting_id(act_msg_id)
                    lst = get_sender_id(st_id,[])
                    lst.append(st_id)
                    count = ''
                    if len(lst)>0:
                        try:
                            lst.remove(int(i['msg_id']))
                        except:
                            pass
                        msg2 = list(workflow_message_center_forward.objects.filter(
                        (Q(to_user = ms.sender_details(request)) | Q(msg_id_id__by_user = ms.sender_details(request))), msg_id__in = lst
                        ).values('to_user','msg_id').order_by('-msg_id').distinct())
                        
                        if len(msg2)>0:
                            act_msg_id = msg2[0]['msg_id']
                        distinct_msg_id = set(i['msg_id'] for i in msg2)
                        count = len(distinct_msg_id) + 1
                        msg2 = [i['to_user'] for i in msg2]
                        to = [i for i in msg2 if i not in to] + to 
                    
                    to = list(set(to))
                    to = move_designation_to_end(to, ms.sender_details(request))
                    to = ','.join(to)
                    if count == 1:
                        count = ''
                    if len(to) > 20:
                        to = (to)[:20] + '... ' + str(count)
                    else:
                        to = (to) + ' ' + str(count)
                    date = i['date'].strftime('%d-%m-%y')
                    time = i['time'].strftime('%H:%M')
                    if act_msg_id < i['msg_id']:
                        act_msg_id = i['msg_id']

                    lst.append(i['msg_id'])
                    lst.sort()
                    flag_inbox = list(workflow_message_center_forward.objects.filter(msg_id__in = lst, to_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                    flag_outbox = list(workflow_message_center.objects.filter(msg_id__in = lst, by_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                    if len(flag_inbox) > 0:
                        i['read_flag'] = flag_inbox[0]['read_flag'] 
                    flag_inbox = flag_inbox + flag_outbox
                    
                    i['star_flag'] = any(item['star_flag'] for item in flag_inbox)
                    i['del_flag'] = any(item['del_flag'] for item in flag_inbox)
                    i['imp_flag'] = any(item['imp_flag'] for item in flag_inbox)

                    
                    #to = i['by_user'][:20]
                    
                    subject = i['subject'][:50]
                    i.update({'date' : date, 'time' : time, 'to' : to,'subject':subject, 'suffix' : 'From: '})
                
                if end > total:
                    end = total
                context = {
                    'start':start,
                    'end':end,
                    'sent':sent,
                    'total':total,
                    'gap':gap
                }

                return JsonResponse(context, safe = False)

            if ajax_type1 == 'trash':
                gap = int(request.POST.get('gap'))
                start = int(request.POST.get('start'))
                end = start + gap

                starred_msg_ids = set(workflow_message_center.objects.filter(
                    Q(by_user=ms.sender_details(request), del_flag=True, workflow_message_center_forward__to_user = search_name) | 
                    Exists(
                        workflow_message_center_forward.objects.filter(
                            msg_id=OuterRef('msg_id'), to_user = ms.sender_details(request), msg_id_id__by_user = search_name,
                            del_flag=True
                        )
                    )
                ).values_list('msg_id', flat=True))
                to_remove = []
                for i in starred_msg_ids:  # Convert to list to avoid modifying the set while iterating
                    if i not in to_remove:
                        st_id = get_starting_id(i)  # Get the starting ID for the current message ID
                        lst = get_sender_id(st_id, [])  # Get the sender IDs based on the starting ID
                        for j in lst:
                            if j in starred_msg_ids and j != i:
                                to_remove.append(j)

                difference = list(starred_msg_ids - set(to_remove))
                sent = list(workflow_message_center.objects.filter(
                    msg_id__in = difference).values(
                    'msg_id',
                    'subject',
                    'workflow_id',
                    'date',
                    'time',
                    'read_flag',
                    'star_flag',
                    'del_flag',
                    'imp_flag',
                    'sender_id',
                    'by_user'
                    ).order_by('-date','-time'))
                # sender_id = [ i['sender_id'] for i in sent]
                # distinct_sender_id = list(set(sender_id))
                # remove_msg_id = []
                # for i in distinct_sender_id:
                #     if i != None:
                #         msg_id = list(custom_filter_msg(lambda x: (x['sender_id'] == i or x['msg_id'] == i), sent))[1:]
                #         for j in msg_id:
                #             remove_msg_id.append(j['msg_id'])
                # remove_msg_id = list(set(remove_msg_id))
                # sent = [d for d in sent if d.get('msg_id') not in remove_msg_id]
                total = len(sent)
                sent = sent[start:end]

                for i in sent:
                    to = [i['by_user']]
                    act_msg_id = i['msg_id']
                    st_id = get_starting_id(act_msg_id)
                    lst = get_sender_id(st_id,[])
                    lst.append(st_id)
                    count = ''
                    if len(lst)>0:
                        try:
                            lst.remove(int(i['msg_id']))
                        except:
                            pass
                        msg2 = list(workflow_message_center_forward.objects.filter(
                        (Q(to_user = ms.sender_details(request)) | Q(msg_id_id__by_user = ms.sender_details(request))), msg_id__in = lst
                        ).values('to_user','msg_id').order_by('-msg_id').distinct())
                        
                        if len(msg2)>0:
                            act_msg_id = msg2[0]['msg_id']
                        distinct_msg_id = set(i['msg_id'] for i in msg2)
                        count = len(distinct_msg_id) + 1
                        msg2 = [i['to_user'] for i in msg2]
                        to = [i for i in msg2 if i not in to] + to 
                    
                    to = list(set(to))
                    to = move_designation_to_end(to, ms.sender_details(request))
                    to = ','.join(to)
                    if count == 1:
                        count = ''
                    if len(to) > 20:
                        to = (to)[:20] + '... ' + str(count)
                    else:
                        to = (to) + ' ' + str(count)
                    date = i['date'].strftime('%d-%m-%y')
                    time = i['time'].strftime('%H:%M')
                    if act_msg_id < i['msg_id']:
                        act_msg_id = i['msg_id']

                    lst.append(i['msg_id'])
                    lst.sort()
                    flag_inbox = list(workflow_message_center_forward.objects.filter(msg_id__in = lst, to_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                    flag_outbox = list(workflow_message_center.objects.filter(msg_id__in = lst, by_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                    if len(flag_inbox) > 0:
                        i['read_flag'] = flag_inbox[0]['read_flag'] 
                    flag_inbox = flag_inbox + flag_outbox
                    
                    i['star_flag'] = any(item['star_flag'] for item in flag_inbox)
                    i['del_flag'] = any(item['del_flag'] for item in flag_inbox)
                    i['imp_flag'] = any(item['imp_flag'] for item in flag_inbox)

                    
                    #to = i['by_user'][:20]
                    
                    subject = i['subject'][:50]
                    i.update({'date' : date, 'time' : time, 'to' : to,'subject':subject, 'suffix' : 'From: '})
                
                if end > total:
                    end = total
                context = {
                    'start':start,
                    'end':end,
                    'sent':sent,
                    'total':total,
                    'gap':gap
                }

                return JsonResponse(context, safe = False)

        if ajax_type == 'AdvancedSearch':
            ajax_type1 = request.POST.get('ajax_type1')
            workflow = []
            if ajax_type1 == 'inbox':
                workflow = list(workflow_message_center.objects.filter(
                        msg_id__in = workflow_message_center_forward.objects.filter(del_flag=False, to_user = ms.sender_details(request), inbox = True).values('msg_id')).values(
                        'by_user', 'workflow_message_center_forward__to_user','workflow_id'
                        ).distinct().order_by('-date','-time'))
                by_user = list(set([i['by_user'] for i in workflow]))
                to_user = list(set([ i['workflow_message_center_forward__to_user'] for i in workflow]))
                workflow_id = list(set([ i['workflow_id'] for i in workflow]))
                workflow = {
                    'by_user' : by_user,
                    'to_user': to_user,
                    'workflow_id' : workflow_id,

                }
            elif ajax_type1 == 'sent':
                workflow = list(workflow_message_center.objects.exclude(type = 2).filter(
                    del_flag = False, by_user = ms.sender_details(request), outbox = True).values_list(
                    'subject', flat = True 
                    ).distinct().order_by('-date','-time'))[:10]

            elif ajax_type1 == 'starred':
                starred_msg_ids = set(workflow_message_center.objects.filter(
                    Q(by_user=ms.sender_details(request), star_flag=True, del_flag=False) | 
                    Exists(
                        workflow_message_center_forward.objects.filter(
                            msg_id=OuterRef('msg_id'),to_user = ms.sender_details(request),
                            star_flag=True,
                            del_flag=False
                        )
                    )
                ).values_list('msg_id', flat=True))
                to_remove = []
                for i in starred_msg_ids:  # Convert to list to avoid modifying the set while iterating
                    if i not in to_remove:
                        st_id = get_starting_id(i)  # Get the starting ID for the current message ID
                        lst = get_sender_id(st_id, [])  # Get the sender IDs based on the starting ID
                        for j in lst:
                            if j in starred_msg_ids and j != i:
                                to_remove.append(j)

                difference = list(starred_msg_ids - set(to_remove))
                workflow = list(workflow_message_center.objects.filter(
                    msg_id__in = difference).values_list(
                    'subject', flat=True
                    ).distinct().order_by('-date','-time'))[:10]

            elif ajax_type1 == 'important':
                starred_msg_ids = set(workflow_message_center.objects.filter(
                    Q(by_user=ms.sender_details(request), imp_flag=True, del_flag=False) | 
                    Exists(
                        workflow_message_center_forward.objects.filter(
                            msg_id=OuterRef('msg_id'),to_user = ms.sender_details(request),
                            imp_flag=True,
                            del_flag=False
                        )
                    )
                ).values_list('msg_id', flat=True))
                to_remove = []
                for i in starred_msg_ids:  # Convert to list to avoid modifying the set while iterating
                    if i not in to_remove:
                        st_id = get_starting_id(i)  # Get the starting ID for the current message ID
                        lst = get_sender_id(st_id, [])  # Get the sender IDs based on the starting ID
                        for j in lst:
                            if j in starred_msg_ids and j != i:
                                to_remove.append(j)

                difference = list(starred_msg_ids - set(to_remove))
                workflow = list(workflow_message_center.objects.filter(
                    msg_id__in = difference).values_list(
                    'subject', flat=True
                    ).distinct().order_by('-date','-time'))[:10]
                
            elif ajax_type1 == 'trash':
                starred_msg_ids = set(workflow_message_center.objects.filter(
                    Q(by_user=ms.sender_details(request), del_flag=True) | 
                    Exists(
                        workflow_message_center_forward.objects.filter(
                            msg_id=OuterRef('msg_id'), to_user = ms.sender_details(request),
                            del_flag=True
                        )
                    )
                ).values_list('msg_id', flat=True))
                to_remove = []
                for i in starred_msg_ids:  # Convert to list to avoid modifying the set while iterating
                    if i not in to_remove:
                        st_id = get_starting_id(i)  # Get the starting ID for the current message ID
                        lst = get_sender_id(st_id, [])  # Get the sender IDs based on the starting ID
                        for j in lst:
                            if j in starred_msg_ids and j != i:
                                to_remove.append(j)

                difference = list(starred_msg_ids - set(to_remove))

                workflow = list(workflow_message_center.objects.filter(
                    msg_id__in = difference).values_list(
                    'subject', flat=True
                    ).distinct().order_by('-date','-time'))[:10]
            return JsonResponse(workflow, safe=False)
    
        if ajax_type == 'searchAll':
            ajax_type1 = request.POST.get('ajax_type1')
            
            from_date = request.POST.get('from_date').split('-')
            from_date = from_date[2] + '-' + from_date[1] + '-' + from_date[0]
            to_date = request.POST.get('to_date').split('-')
            to_date = to_date[2] + '-' + to_date[1] + '-' + to_date[0]
            workflow_id = request.POST.get('workflow_id').split(',')
            sent_by = request.POST.get('sent_by').split(',')
            sent_to = request.POST.get('sent_to').split(',')
            subject = request.POST.get('subject')
            message = request.POST.get('message')
            if workflow_id == ['']:
                workflow_id = list(workflow_message_center.objects.values_list('workflow_id',flat=True))
            if sent_by == ['']:
                sent_by = list(workflow_message_center.objects.values_list('by_user',flat=True))
            if sent_to == ['']:
                sent_to = list(workflow_message_center_forward.objects.values_list('to_user',flat=True))
            if subject == '':
                subject = list(workflow_message_center.objects.values_list('subject',flat=True))
            else:
                subject = [subject]            
        
            all_search_ids = list(workflow_message_center.objects.filter(
                    workflow_id__in = workflow_id,
                    by_user__in = sent_by,
                    subject__in = subject,
                    workflow_message_center_forward__to_user__in = sent_to,
                    date__gte = from_date,
                    date__lte = to_date
                ).values_list('msg_id',flat=True))
            if message != '':
                all_remarks = list(workflow_message_center.objects.filter(
                    msg_id__in = all_search_ids
                ).values('msg_id','remarks'))
                all_search_ids = []
                for i in all_remarks:
                    try:
                        msg = ed.decryptWithAesEinspect(i['remarks'])
                    except:
                        msg = i['remarks']
                    if message in msg:
                        all_search_ids.append(i['msg_id'])
            final_search_id = []
            for i in all_search_ids:
                if i not in final_search_id:
                    final_search_id.append(i)
                    st_id = get_starting_id(i)
                    final_search_id.extend(get_sender_id(st_id, []))  
            if ajax_type1 == 'inbox':
                gap = int(request.POST.get('gap'))
                start = int(request.POST.get('start'))
                end = start + gap
                sent = list(workflow_message_center.objects.filter(
                    msg_id__in = workflow_message_center_forward.objects.filter(del_flag=False, to_user = ms.sender_details(request), inbox = True).values('msg_id')).values(
                    'msg_id',
                    'subject',
                    'workflow_id',
                    'date',
                    'time',
                    'read_flag',
                    'star_flag',
                    'del_flag',
                    'imp_flag',
                    'sender_id',
                    'by_user'
                    ).order_by('-date','-time'))
                
                sent = list(custom_filter_msg(lambda x:x['msg_id'] in final_search_id, sent))
                total = len(sent)
                sent = sent[start:end]
                for i in sent:
                    to = [i['by_user']]
                    act_msg_id = i['msg_id']
                    st_id = get_starting_id(act_msg_id)
                    lst = get_sender_id(st_id,[])
                    lst.append(st_id)
                    count = ''
                    if len(lst)>0:
                        try:
                            lst.remove(int(i['msg_id']))
                        except:
                            pass
                        msg2 = list(workflow_message_center_forward.objects.filter(
                        (Q(to_user = ms.sender_details(request)) | Q(msg_id_id__by_user = ms.sender_details(request))), msg_id__in = lst
                        ).values('to_user','msg_id').order_by('-msg_id').distinct())
                        
                        if len(msg2)>0:
                            act_msg_id = msg2[0]['msg_id']
                        distinct_msg_id = set(i['msg_id'] for i in msg2)
                        count = len(distinct_msg_id) + 1
                        msg2 = [i['to_user'] for i in msg2]
                        to = [i for i in msg2 if i not in to] + to 
                    
                    to = list(set(to))
                    to = move_designation_to_end(to, ms.sender_details(request))
                    to = ','.join(to)
                    if count == 1:
                        count = ''
                    if len(to) > 20:
                        to = (to)[:20] + '... ' + str(count)
                    else:
                        to = (to) + ' ' + str(count)
                    date = i['date'].strftime('%d-%m-%y')
                    time = i['time'].strftime('%H:%M')
                    if act_msg_id < i['msg_id']:
                        act_msg_id = i['msg_id']

                    # i['read_flag'] = False
                    # i['star_flag'] = False
                    # i['del_flag'] = False
                    # i['imp_flag'] = False
                    lst.append(i['msg_id'])
                    lst.sort()
                    flag_inbox = list(workflow_message_center_forward.objects.filter(msg_id__in = lst, to_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                    flag_outbox = list(workflow_message_center.objects.filter(msg_id__in = lst, by_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                    if len(flag_inbox) > 0:
                        i['read_flag'] = flag_inbox[0]['read_flag'] 
                    flag_inbox = flag_inbox + flag_outbox
                    
                    i['star_flag'] = any(item['star_flag'] for item in flag_inbox)
                    i['del_flag'] = any(item['del_flag'] for item in flag_inbox)
                    i['imp_flag'] = any(item['imp_flag'] for item in flag_inbox)

                    
                    #to = i['by_user'][:20]
                    
                    subject = i['subject'][:50]
                    i.update({'date' : date, 'time' : time, 'to' : to,'subject':subject, 'suffix' : 'From: '})
                
                if end > total:
                    end = total
                context = {
                    'start':start,
                    'end':end,
                    'sent':sent,
                    'total':total,
                    'gap':gap
                }

                return JsonResponse(context, safe = False)

            if ajax_type1 == 'sent':
                gap = int(request.POST.get('gap'))
                start = int(request.POST.get('start'))
                end = start + gap
                sent = list(workflow_message_center.objects.exclude(type = 2).filter(
                    del_flag = False, by_user = ms.sender_details(request), outbox = True).values(
                    'msg_id',
                    'subject',
                    'workflow_id',
                    'date',
                    'time',
                    'read_flag',
                    'star_flag',
                    'del_flag',
                    'imp_flag'
                    ).order_by('-date','-time'))
                sent = list(custom_filter_msg(lambda x:x['msg_id'] in final_search_id, sent))
                total = len(sent)
                sent = sent[start:end]
                msg = workflow_message_center_forward.objects.filter(
                    msg_id__in = [ i['msg_id'] for i in sent]
                    ).values('to_user','msg_id')
                mapping = {}
                [mapping.setdefault(insp['msg_id'], []).append(insp['to_user']) for insp in msg]
                for i in sent:
                    date = i['date'].strftime('%d-%m-%y')
                    time = i['time'].strftime('%H:%M')
                    to = mapping.get(i['msg_id'],[])
                    # lst = []
                    # lst = get_sender_id(i['msg_id'], lst)
                    # lst.append(i['msg_id'])
                    st_id = get_starting_id(i['msg_id'])
                    lst = get_sender_id(st_id,[])
                    lst.append(st_id)
                    count = ''
                    if len(lst)>0:
                        try:
                            lst.remove(int(i['msg_id']))
                        except:
                            pass
                        msg2 = list(workflow_message_center_forward.objects.filter(
                        (Q(to_user = ms.sender_details(request)) | Q(msg_id_id__by_user = ms.sender_details(request))), msg_id__in = lst
                        ).values('to_user','msg_id').order_by('-msg_id').distinct())
                        distinct_msg_id = set(i['msg_id'] for i in msg2)
                        
                        count = len(distinct_msg_id) + 1
                        msg2 = [i['to_user'] for i in msg2]
                        to = [i for i in msg2 if i not in to] + to 
                    to = list(set(to))
                    to = move_designation_to_end(to, ms.sender_details(request))
                    to = ','.join(to)
                    if count == 1:
                        count = ''
                    if len(to) > 20:
                        to = (to)[:20] + '... ' + str(count)
                    else:
                        to = (to) + ' ' + str(count)
                    
                    i['star_flag'] = False
                    i['del_flag'] = False
                    i['imp_flag'] = False
                    lst.append(i['msg_id'])
                    lst.sort()
                    flag_inbox = list(workflow_message_center_forward.objects.filter(msg_id__in = lst, to_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                    flag_outbox = list(workflow_message_center.objects.filter(msg_id__in = lst, by_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                    if len(flag_inbox) > 0:
                        i['read_flag'] = flag_inbox[0]['read_flag'] 
                    # else:
                    #     i['read_flag'] = False
                    flag_inbox = flag_inbox + flag_outbox
                    
                    i['star_flag'] = any(item['star_flag'] for item in flag_inbox)
                    i['del_flag'] = any(item['del_flag'] for item in flag_inbox)
                    i['imp_flag'] = any(item['imp_flag'] for item in flag_inbox)

                    subject = i['subject'][:50]
                    i.update({'date' : date, 'time' : time, 'to' : to,'subject':subject,  'suffix' : 'To: '})
                
                if end > total:
                    end = total
                context = {
                    'start':start,
                    'end':end,
                    'sent':sent,
                    'total':total,
                    'gap':gap
                }
                return JsonResponse(context, safe = False)

            if ajax_type1 == 'starred':
                gap = int(request.POST.get('gap'))
                start = int(request.POST.get('start'))
                end = start + gap

                starred_msg_ids = set(workflow_message_center.objects.filter(
                    Q(by_user=ms.sender_details(request), star_flag=True, del_flag=False) | 
                    Exists(
                        workflow_message_center_forward.objects.filter(
                            msg_id=OuterRef('msg_id'), to_user = ms.sender_details(request),
                            star_flag=True,
                            del_flag=False
                        )
                    )
                ).values_list('msg_id', flat=True))
                to_remove = []
                for i in starred_msg_ids:  # Convert to list to avoid modifying the set while iterating
                    if i not in to_remove:
                        st_id = get_starting_id(i)  # Get the starting ID for the current message ID
                        lst = get_sender_id(st_id, [])  # Get the sender IDs based on the starting ID
                        for j in lst:
                            if j in starred_msg_ids and j != i:
                                to_remove.append(j)

                difference = list(starred_msg_ids - set(to_remove))
                sent = list(workflow_message_center.objects.filter(
                    msg_id__in = difference).values(
                    'msg_id',
                    'subject',
                    'workflow_id',
                    'date',
                    'time',
                    'read_flag',
                    'star_flag',
                    'del_flag',
                    'imp_flag',
                    'sender_id',
                    'by_user'
                    ).order_by('-date','-time'))
                sent = list(custom_filter_msg(lambda x:x['msg_id'] in final_search_id, sent))
                # sender_id = [ i['sender_id'] for i in sent]
                # distinct_sender_id = list(set(sender_id))
                # remove_msg_id = []
                # for i in distinct_sender_id:
                #     if i != None:
                #         msg_id = list(custom_filter_msg(lambda x: (x['sender_id'] == i or x['msg_id'] == i), sent))[1:]
                #         for j in msg_id:
                #             remove_msg_id.append(j['msg_id'])
                # remove_msg_id = list(set(remove_msg_id))
                # sent = [d for d in sent if d.get('msg_id') not in remove_msg_id]
                total = len(sent)
                sent = sent[start:end]

                for i in sent:
                    to = [i['by_user']]
                    act_msg_id = i['msg_id']
                    st_id = get_starting_id(act_msg_id)
                    lst = get_sender_id(st_id,[])
                    lst.append(st_id)
                    count = ''
                    if len(lst)>0:
                        try:
                            lst.remove(int(i['msg_id']))
                        except:
                            pass
                        msg2 = list(workflow_message_center_forward.objects.filter(
                        (Q(to_user = ms.sender_details(request)) | Q(msg_id_id__by_user = ms.sender_details(request))), msg_id__in = lst
                        ).values('to_user','msg_id').order_by('-msg_id').distinct())
                        
                        if len(msg2)>0:
                            act_msg_id = msg2[0]['msg_id']
                        distinct_msg_id = set(i['msg_id'] for i in msg2)
                        count = len(distinct_msg_id) + 1
                        msg2 = [i['to_user'] for i in msg2]
                        to = [i for i in msg2 if i not in to] + to 
                    
                    to = list(set(to))
                    to = move_designation_to_end(to, ms.sender_details(request))
                    to = ','.join(to)
                    if count == 1:
                        count = ''
                    if len(to) > 20:
                        to = (to)[:20] + '... ' + str(count)
                    else:
                        to = (to) + ' ' + str(count)
                    date = i['date'].strftime('%d-%m-%y')
                    time = i['time'].strftime('%H:%M')
                    if act_msg_id < i['msg_id']:
                        act_msg_id = i['msg_id']
                    lst.append(i['msg_id'])
                    lst.sort()
                    flag_inbox = list(workflow_message_center_forward.objects.filter(msg_id__in = lst, to_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                    flag_outbox = list(workflow_message_center.objects.filter(msg_id__in = lst, by_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                    if len(flag_inbox) > 0:
                        i['read_flag'] = flag_inbox[0]['read_flag'] 
                    flag_inbox = flag_inbox + flag_outbox
                    
                    i['star_flag'] = any(item['star_flag'] for item in flag_inbox)
                    i['del_flag'] = any(item['del_flag'] for item in flag_inbox)
                    i['imp_flag'] = any(item['imp_flag'] for item in flag_inbox)

                    
                    #to = i['by_user'][:20]
                    
                    subject = i['subject'][:50]
                    i.update({'date' : date, 'time' : time, 'to' : to,'subject':subject, 'suffix' : 'From: '})
                
                if end > total:
                    end = total
                context = {
                    'start':start,
                    'end':end,
                    'sent':sent,
                    'total':total,
                    'gap':gap
                }

                return JsonResponse(context, safe = False)

            if ajax_type1 == 'important':
                gap = int(request.POST.get('gap'))
                start = int(request.POST.get('start'))
                end = start + gap

                starred_msg_ids = set(workflow_message_center.objects.filter(
                    Q(by_user=ms.sender_details(request), imp_flag=True, del_flag=False) | 
                    Exists(
                        workflow_message_center_forward.objects.filter(
                            msg_id=OuterRef('msg_id'),to_user = ms.sender_details(request),
                            imp_flag=True,
                            del_flag=False
                        )
                    )
                ).values_list('msg_id', flat=True))
                to_remove = []
                for i in starred_msg_ids:  # Convert to list to avoid modifying the set while iterating
                    if i not in to_remove:
                        st_id = get_starting_id(i)  # Get the starting ID for the current message ID
                        lst = get_sender_id(st_id, [])  # Get the sender IDs based on the starting ID
                        for j in lst:
                            if j in starred_msg_ids and j != i:
                                to_remove.append(j)

                difference = list(starred_msg_ids - set(to_remove))
                sent = list(workflow_message_center.objects.filter(
                    msg_id__in = difference).values(
                    'msg_id',
                    'subject',
                    'workflow_id',
                    'date',
                    'time',
                    'read_flag',
                    'star_flag',
                    'del_flag',
                    'imp_flag',
                    'sender_id',
                    'by_user'
                    ).order_by('-date','-time'))
                sent = list(custom_filter_msg(lambda x:x['msg_id'] in final_search_id, sent))
                # sender_id = [ i['sender_id'] for i in sent]
                # distinct_sender_id = list(set(sender_id))
                # remove_msg_id = []
                # for i in distinct_sender_id:
                #     if i != None:
                #         msg_id = list(custom_filter_msg(lambda x: (x['sender_id'] == i or x['msg_id'] == i), sent))[1:]
                #         for j in msg_id:
                #             remove_msg_id.append(j['msg_id'])
                # remove_msg_id = list(set(remove_msg_id))
                # sent = [d for d in sent if d.get('msg_id') not in remove_msg_id]
                total = len(sent)
                sent = sent[start:end]

                for i in sent:
                    to = [i['by_user']]
                    act_msg_id = i['msg_id']
                    st_id = get_starting_id(act_msg_id)
                    lst = get_sender_id(st_id,[])
                    lst.append(st_id)
                    count = ''
                    if len(lst)>0:
                        try:
                            lst.remove(int(i['msg_id']))
                        except:
                            pass
                        msg2 = list(workflow_message_center_forward.objects.filter(
                        (Q(to_user = ms.sender_details(request)) | Q(msg_id_id__by_user = ms.sender_details(request))), msg_id__in = lst
                        ).values('to_user','msg_id').order_by('-msg_id').distinct())
                        
                        if len(msg2)>0:
                            act_msg_id = msg2[0]['msg_id']
                        distinct_msg_id = set(i['msg_id'] for i in msg2)
                        count = len(distinct_msg_id) + 1
                        msg2 = [i['to_user'] for i in msg2]
                        to = [i for i in msg2 if i not in to] + to 
                    
                    to = list(set(to))
                    to = move_designation_to_end(to, ms.sender_details(request))
                    to = ','.join(to)
                    if count == 1:
                        count = ''
                    if len(to) > 20:
                        to = (to)[:20] + '... ' + str(count)
                    else:
                        to = (to) + ' ' + str(count)
                    date = i['date'].strftime('%d-%m-%y')
                    time = i['time'].strftime('%H:%M')
                    if act_msg_id < i['msg_id']:
                        act_msg_id = i['msg_id']

                    lst.append(i['msg_id'])
                    lst.sort()
                    flag_inbox = list(workflow_message_center_forward.objects.filter(msg_id__in = lst, to_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                    flag_outbox = list(workflow_message_center.objects.filter(msg_id__in = lst, by_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                    if len(flag_inbox) > 0:
                        i['read_flag'] = flag_inbox[0]['read_flag'] 
                    flag_inbox = flag_inbox + flag_outbox
                    
                    i['star_flag'] = any(item['star_flag'] for item in flag_inbox)
                    i['del_flag'] = any(item['del_flag'] for item in flag_inbox)
                    i['imp_flag'] = any(item['imp_flag'] for item in flag_inbox)

                    
                    #to = i['by_user'][:20]
                    
                    subject = i['subject'][:50]
                    i.update({'date' : date, 'time' : time, 'to' : to,'subject':subject, 'suffix' : 'From: '})
                
                if end > total:
                    end = total
                context = {
                    'start':start,
                    'end':end,
                    'sent':sent,
                    'total':total,
                    'gap':gap
                }

                return JsonResponse(context, safe = False)

            if ajax_type1 == 'trash':
                gap = int(request.POST.get('gap'))
                start = int(request.POST.get('start'))
                end = start + gap

                starred_msg_ids = set(workflow_message_center.objects.filter(
                    Q(by_user=ms.sender_details(request), del_flag=True) | 
                    Exists(
                        workflow_message_center_forward.objects.filter(
                            msg_id=OuterRef('msg_id'), to_user = ms.sender_details(request),
                            del_flag=True
                        )
                    )
                ).values_list('msg_id', flat=True))
                to_remove = []
                for i in starred_msg_ids:  # Convert to list to avoid modifying the set while iterating
                    if i not in to_remove:
                        st_id = get_starting_id(i)  # Get the starting ID for the current message ID
                        lst = get_sender_id(st_id, [])  # Get the sender IDs based on the starting ID
                        for j in lst:
                            if j in starred_msg_ids and j != i:
                                to_remove.append(j)

                difference = list(starred_msg_ids - set(to_remove))
                sent = list(workflow_message_center.objects.filter(
                    msg_id__in = difference).values(
                    'msg_id',
                    'subject',
                    'workflow_id',
                    'date',
                    'time',
                    'read_flag',
                    'star_flag',
                    'del_flag',
                    'imp_flag',
                    'sender_id',
                    'by_user'
                    ).order_by('-date','-time'))
                sent = list(custom_filter_msg(lambda x:x['msg_id'] in final_search_id, sent))
                # sender_id = [ i['sender_id'] for i in sent]
                # distinct_sender_id = list(set(sender_id))
                # remove_msg_id = []
                # for i in distinct_sender_id:
                #     if i != None:
                #         msg_id = list(custom_filter_msg(lambda x: (x['sender_id'] == i or x['msg_id'] == i), sent))[1:]
                #         for j in msg_id:
                #             remove_msg_id.append(j['msg_id'])
                # remove_msg_id = list(set(remove_msg_id))
                # sent = [d for d in sent if d.get('msg_id') not in remove_msg_id]
                total = len(sent)
                sent = sent[start:end]

                for i in sent:
                    to = [i['by_user']]
                    act_msg_id = i['msg_id']
                    st_id = get_starting_id(act_msg_id)
                    lst = get_sender_id(st_id,[])
                    lst.append(st_id)
                    count = ''
                    if len(lst)>0:
                        try:
                            lst.remove(int(i['msg_id']))
                        except:
                            pass
                        msg2 = list(workflow_message_center_forward.objects.filter(
                        (Q(to_user = ms.sender_details(request)) | Q(msg_id_id__by_user = ms.sender_details(request))), msg_id__in = lst
                        ).values('to_user','msg_id').order_by('-msg_id').distinct())
                        
                        if len(msg2)>0:
                            act_msg_id = msg2[0]['msg_id']
                        distinct_msg_id = set(i['msg_id'] for i in msg2)
                        count = len(distinct_msg_id) + 1
                        msg2 = [i['to_user'] for i in msg2]
                        to = [i for i in msg2 if i not in to] + to 
                    
                    to = list(set(to))
                    to = move_designation_to_end(to, ms.sender_details(request))
                    to = ','.join(to)
                    if count == 1:
                        count = ''
                    if len(to) > 20:
                        to = (to)[:20] + '... ' + str(count)
                    else:
                        to = (to) + ' ' + str(count)
                    date = i['date'].strftime('%d-%m-%y')
                    time = i['time'].strftime('%H:%M')
                    if act_msg_id < i['msg_id']:
                        act_msg_id = i['msg_id']

                    lst.append(i['msg_id'])
                    lst.sort()
                    flag_inbox = list(workflow_message_center_forward.objects.filter(msg_id__in = lst, to_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                    flag_outbox = list(workflow_message_center.objects.filter(msg_id__in = lst, by_user = ms.sender_details(request)).values('read_flag','star_flag','del_flag','imp_flag').order_by('-msg_id'))
                    if len(flag_inbox) > 0:
                        i['read_flag'] = flag_inbox[0]['read_flag'] 
                    flag_inbox = flag_inbox + flag_outbox
                    
                    i['star_flag'] = any(item['star_flag'] for item in flag_inbox)
                    i['del_flag'] = any(item['del_flag'] for item in flag_inbox)
                    i['imp_flag'] = any(item['imp_flag'] for item in flag_inbox)

                    
                    #to = i['by_user'][:20]
                    
                    subject = i['subject'][:50]
                    i.update({'date' : date, 'time' : time, 'to' : to,'subject':subject, 'suffix' : 'From: '})
                
                if end > total:
                    end = total
                context = {
                    'start':start,
                    'end':end,
                    'sent':sent,
                    'total':total,
                    'gap':gap
                }

                return JsonResponse(context, safe = False)

        if ajax_type == 'chats':
            chat_type = request.POST.get('chat_type')
            if chat_type == 'fetchChats':
                by_user = ms.sender_details(request)

                group_mem = list(workflow_chat_group_member.objects.filter(group_member = by_user, group_id_id__created = True).values_list('group_id', flat=True).distinct())
                
                last_messages = list(
                    workflow_chat_center.objects
                    .filter(Q(sender=by_user) | Q(receiver=by_user), group_id_id__workflow_chat_group_member__group_member=by_user, group_id_id__created = False)
                    .annotate(
                        last_date=Max('date'),
                        last_time=Max('time'),
                        unread_msg_count=Count('chat_id', filter=Q(receiver=by_user, read_flag=False))
                    )
                    .annotate(
                            row_number=Window(
                                expression=RowNumber(),
                                partition_by=F('group_id'),
                                order_by=(F('date').desc(), F('time').desc())
                            )
                        ).values(
                            'group_id',
                            'group_id_id__workflow_chat_group_member__group_name',
                            'last_date',
                            'last_time',
                            'message',
                            'doc_text',
                            'unread_msg_count',
                            'row_number',
                            'group_id_id__created'
                            )
                )
                unread_counts = (
                    workflow_chat_center.objects
                    .filter(Q(sender=by_user) | Q(receiver=by_user), group_id_id__workflow_chat_group_member__group_member=by_user,group_id_id__created = False)
                    .filter(read_flag=False,receiver=by_user)  # Count only unread messages
                    .values('group_id')  # Group by group_id
                    .annotate(total_unread=Count('chat_id'))  # Count unread messages
                )
                unread_count_dict = {item['group_id']: item['total_unread'] for item in unread_counts}
                
                last_messages_g = list(
                    workflow_chat_center.objects
                    .filter(group_id__in = group_mem)
                    .annotate(
                        last_date=Max('date'),
                        last_time=Max('time'),
                        unread_msg_count=Count('chat_id', filter=Q(receiver=by_user, read_flag=False))
                    )
                    .annotate(
                            row_number=Window(
                                expression=RowNumber(),
                                partition_by=F('group_id'),
                                order_by=(F('date').desc(), F('time').desc())
                            )
                        ).values(
                            'group_id',
                            'group_id_id__workflow_chat_group_member__group_name',
                            'last_date',
                            'last_time',
                            'doc_text',
                            'message',
                            'unread_msg_count',
                            'row_number',
                            'group_id_id__created'
                            )
                )
                unread_counts_g = (
                    workflow_chat_center.objects
                    .filter(group_id__in = group_mem)
                    .filter(read_flag=False, receiver=by_user)  # Count only unread messages
                    .values('group_id')  # Group by group_id
                    .annotate(total_unread = Count('chat_id'))  # Count unread messages
                )
                unread_count_dict_g = {item['group_id']: item['total_unread'] for item in unread_counts_g}
                last_messages.extend(last_messages_g)
                unread_count_dict.update(unread_count_dict_g)

                last_messages = list(custom_filter_msg(lambda x:x['row_number'] == 1, last_messages))
                last_messages = sorted(last_messages, key=lambda x: (x['last_date'], x['last_time']), reverse=True)
                total_unread_msg, chat_details = 0, []
                
                for i in last_messages:
                    total_unread_msg += 1 if unread_count_dict.get(i['group_id'], 0) > 0 else 0
                    chat_details.append({
                        'group_id': str(i['group_id']) if i['group_id_id__created'] else '0',
                        'group_name': i['group_id_id__workflow_chat_group_member__group_name'],
                        'date': i['last_date'],
                        'time': i['last_time'],
                        'message': i['doc_text'] if i['group_id'] in group_mem and i['message'] == None else i['message'],
                        'unread_msg': unread_count_dict.get(i['group_id'], 0)
                    })
                
                context = {
                    'chat_details' : chat_details,
                    'total_unread_msg'  : total_unread_msg,
                }

                return JsonResponse(context, safe = False)

            if chat_type == 'fetchChatsDetails':
                by_user = ms.sender_details(request)
                userName = request.POST.get('userName')
                GroupId = request.POST.get('GroupId')
                chat_details = []
                if GroupId == '0':
                    members = [by_user,userName]
                    distinct_group_ids = (
                            workflow_chat_group_member.objects
                            .filter(group_member__in=members)
                            .values('group_id')
                            .annotate(member_count=models.Count('group_member'))
                            .filter(member_count=len(members))
                            .distinct()
                        )
                    distinct_ids_list = [
                            group['group_id'] for group in distinct_group_ids
                            if set(members).issubset(
                                workflow_chat_group_member.objects.filter(group_id=group['group_id']).values_list('group_member', flat=True)
                            )
                        ]
                    
                    if len(distinct_ids_list):
                        chat_details = list(workflow_chat_center.objects.filter(group_id = distinct_ids_list[0]).values(
                                        'sender','receiver','date','time','doc','doc_type','read_flag','doc_text',
                                        'sender_star_flag','receiver_star_flag','sender_del_flag',
                                        'receiver_del_flag','self_id','message','reply','self_id_id__message'
                                    ).order_by('date','time'))
                        
                        workflow_chat_center.objects.filter(group_id = distinct_ids_list[0], receiver = by_user).update(read_flag = True)
                else:
                    chat_id = workflow_chat_center.objects.filter(Q(Q(sender = by_user)|Q(receiver = by_user)) | Q(message__isnull = True), group_id = int(GroupId)).values('date','time').annotate(chat_id=Max('chat_id')).distinct()
                    
                    chat_id = list(i['chat_id'] for i in chat_id)

                    chat_details = list(workflow_chat_center.objects.filter(chat_id__in = chat_id).values(
                                        'sender','receiver','date','time','doc','doc_type','read_flag','doc_text',
                                        'sender_star_flag','receiver_star_flag','sender_del_flag',
                                        'receiver_del_flag','self_id','message','reply','self_id_id__message'
                                    ).order_by('date','time'))
                    
                    workflow_chat_center.objects.filter(group_id = int(GroupId), receiver = by_user).update(read_flag = True)
                
                
                chat_details_data = []
                context = {
                    'chat_details_data' : chat_details_data,
                    'chat_details' : chat_details,
                    'by_user' : by_user,
                }

                return JsonResponse(context, safe = False)

            if chat_type == 'sendText':
                messageText = request.POST.get('messageText')
                toUser = request.POST.get('toUser')
                groupId = request.POST.get('groupId')
                curr_date = datetime.datetime.now()
                curr_time = curr_date.time()
                by_user = ms.sender_details(request)

                if groupId == '0':
                    members = [by_user, toUser]

                    distinct_group_ids = (
                        workflow_chat_group_member.objects
                        .filter(group_member__in=members)
                        .values('group_id')
                        .annotate(member_count=models.Count('group_member'))
                        .filter(member_count=len(members))
                        .distinct()
                    )
                    distinct_ids_list = [
                            group['group_id'] for group in distinct_group_ids
                            if set(members).issubset(
                                workflow_chat_group_member.objects.filter(group_id=group['group_id'], group_id_id__created = False).values_list('group_member', flat=True)
                            )
                        ]
                    if len(distinct_ids_list) == 0:
                        gd = workflow_chat_group.objects.create(date = curr_date, desc = None)
                        workflow_chat_group_member.objects.create(group_name = members[0],group_member = members[1],group_id = gd)
                        workflow_chat_group_member.objects.create(group_name = members[1],group_member = members[0],group_id = gd)
                    else:
                        gd = workflow_chat_group.objects.get(group_id = distinct_ids_list[0])
                    workflow_chat_center.objects.create(
                        sender = by_user,
                        receiver  = toUser,
                        date = curr_date,
                        time  = curr_time,
                        doc  = None,
                        doc_type = None,
                        message = messageText,
                        group_id = gd)
                
                else:
                    gp_mem = workflow_chat_group_member.objects.exclude(group_member = by_user).filter(group_id = int(groupId), remove_flag = False).values('group_member')
                    for i in gp_mem:
                        workflow_chat_center.objects.create(
                            sender = by_user,
                            receiver  = i['group_member'],
                            date = curr_date,
                            time  = curr_time,
                            doc  = None,
                            doc_type = None,
                            message = messageText,
                            group_id_id = int(groupId))
                
                context = {
                    'date' : curr_date,
                    'time'  : curr_time,
                }

                return JsonResponse(context, safe = False)

            if chat_type == 'sendAttachement':
                messageText = request.POST.get('messageText')
                toUser = request.POST.get('toUser')
                groupId = request.POST.get('groupId')
                docType = request.POST.get('docType')
                try:
                    file = request.FILES['file']
                except:
                    file = None
                curr_date = datetime.datetime.now()
                curr_time = curr_date.time()
                by_user = ms.sender_details(request)

                if groupId == '0':
                    members = [by_user, toUser]

                    distinct_group_ids = (
                        workflow_chat_group_member.objects
                        .filter(group_member__in=members)
                        .values('group_id')
                        .annotate(member_count=models.Count('group_member'))
                        .filter(member_count=len(members))
                        .distinct()
                    )
                    distinct_ids_list = [
                            group['group_id'] for group in distinct_group_ids
                            if set(members).issubset(
                                workflow_chat_group_member.objects.filter(group_id=group['group_id'], group_id_id__created = False).values_list('group_member', flat=True)
                            )
                        ]
                    if len(distinct_ids_list) == 0:
                        gd = workflow_chat_group.objects.create(date = curr_date, desc = None)
                        workflow_chat_group_member.objects.create(group_name = members[0],group_member = members[1],group_id = gd)
                        workflow_chat_group_member.objects.create(group_name = members[1],group_member = members[0],group_id = gd)
                    else:
                        gd = workflow_chat_group.objects.get(group_id = distinct_ids_list[0])
                    workflow_chat_center.objects.create(
                        sender = by_user,
                        receiver  = toUser,
                        date = curr_date,
                        time  = curr_time,
                        message = None,
                        group_id = gd,
                        doc = file,
                        doc_type = docType,
                        doc_text = messageText)
                
                else:
                    gp_mem = workflow_chat_group_member.objects.exclude(group_member = by_user).filter(group_id = int(groupId), remove_flag = False).values('group_member')
                    for i in gp_mem:
                        workflow_chat_center.objects.create(
                            sender = by_user,
                            receiver  = i['group_member'],
                            date = curr_date,
                            time  = curr_time,
                            message = None,
                            doc = file,
                            doc_type = docType,
                            doc_text = messageText,
                            group_id_id = int(groupId))
                context = {
                    'date' : curr_date,
                    'time'  : curr_time,
                }

                return JsonResponse(context, safe = False)

            if chat_type == 'createGroup':
                by_user = ms.sender_details(request)
                allData = json.loads(request.POST.get('allData'))
                
                groupName = request.POST.get('groupName')
                groupDesc = request.POST.get('groupDesc')
                curr_date = datetime.datetime.now()
                curr_time = curr_date.time()
                group_id = workflow_chat_group.objects.create(created = True, date = curr_date, desc = groupDesc)
                for i in allData:
                    if i['delete'] == False:
                        workflow_chat_group_member.objects.create(group_name = groupName, group_member = i['member'], group_admin = i['checked'], group_id = group_id, added_by = by_user, date = curr_date)

                    
                workflow_chat_center.objects.create(
                        sender = by_user,
                        receiver  = groupName,
                        date = curr_date,
                        time  = curr_time,
                        message = None,
                        group_id = group_id,
                        doc = None,
                        doc_type = None,
                        doc_text = 'Group Created')
                
                context = {
                    'date' : curr_date,
                    'time'  : curr_time,
                    'val': groupName,
                    'id':group_id.group_id
                }

                return JsonResponse(context, safe = False)

            if chat_type == 'fetchEditGroup':
                by_user = ms.sender_details(request)
                groupId = request.POST.get('groupId')
                group_data = list(workflow_chat_group_member.objects.filter(group_id = int(groupId), remove_flag = False).values(
                    'group_name','group_member','group_admin','remove_flag','added_by','removed_by','group_id_id__desc'
                ).order_by('member_id'))

                added_by = True if group_data[0]['added_by'] == by_user else False
                admin_data = list(custom_filter_msg(lambda x: x['group_member'] == by_user, group_data))
                is_admin = True if admin_data[0]['group_admin'] else False
                group_name =  group_data[0]['group_name'] if group_data[0]['group_name'] else ''
                group_desc = group_data[0]['group_id_id__desc'] if group_data[0]['group_id_id__desc'] else ''
                context = {
                    'group_data' : group_data,
                    'by_user':by_user,
                    'added_by':added_by,
                    'is_admin':is_admin,
                    'group_name':group_name,
                    'group_desc':group_desc
                }

                return JsonResponse(context, safe = False)

            if chat_type == 'editGroup':
                by_user = ms.sender_details(request)
                allData = json.loads(request.POST.get('allData'))
                
                groupName = request.POST.get('groupName')
                groupDesc = request.POST.get('groupDesc')
                groupId = request.POST.get('groupId')
                curr_date = datetime.datetime.now()
                curr_time = curr_date.time()
                workflow_chat_group.objects.filter(group_id = groupId).update(desc = groupDesc)
                deleted, added = [], []
                for i in allData:
                    if workflow_chat_group_member.objects.filter(group_id = groupId, group_member = i['member']).exists():
                        if i['delete'] == False:
                            if workflow_chat_group_member.objects.filter(group_id = groupId, group_member = i['member'], remove_flag = True).exists():
                                added.append(i['member'])
                            workflow_chat_group_member.objects.filter(group_id = groupId, group_member = i['member']).update(
                                group_name = groupName, group_admin = i['checked'], remove_flag = False
                            )
                            
                        else:
                            workflow_chat_group_member.objects.filter(group_id = groupId, group_member = i['member']).update(
                                group_name = groupName, group_admin = i['checked'], remove_flag = True
                            )
                            deleted.append(i['member'])
                    else:
                        if i['delete'] == False:
                            workflow_chat_group_member.objects.create(group_name = groupName, group_member = i['member'], group_admin = i['checked'], group_id_id = int(groupId), added_by = by_user, date = curr_date)
                            added.append(i['member'])
                if len(added):
                    added = ', '.join(added)
                    added = 'Member added- ' + added
                else:
                    added = ''
                if len(deleted):
                    deleted = ', '.join(deleted)
                    deleted = ' Member Deleted- ' + deleted  
                else:
                    deleted = ''
                if len(added) or len(deleted):
                    added = added + deleted
                    workflow_chat_center.objects.create(
                        sender = by_user,
                        receiver  = groupName,
                        date = curr_date,
                        time  = curr_time,
                        message = None,
                        group_id_id = int(groupId),
                        doc = None,
                        doc_type = None,
                        doc_text = added)
                
                context = {
                    'date' : curr_date,
                    'time'  : curr_time,
                    'val': groupName,
                    'id':groupId
                }

                return JsonResponse(context, safe = False)

        return JsonResponse({'success': False}, status=400)

    

    # activity = workflow_activity.objects.filter(del_flag = False, can_initiate = True).values('activity_name')
    activity = []
    try:
        type_tbl_name = globals() [ms.type_table]
        type_col_name = ms.type_column
        type_condition = ms.type_condition
        type_order = ms.type_order
        if type_tbl_name != None:
            activity = list(type_tbl_name.objects.filter(**type_condition).values_list(type_col_name, flat = True).order_by(*type_order))
    except:
        pass
    designation = []
    try:
        table_name = globals()[ms.user_table]
        column_name = ms.user_column
        row_order = ms.user_order
        condition = ms.user_condition
        separator = ms.separator
        data = list(table_name.objects.filter(**condition).values(*column_name).order_by(*row_order))
        first_key = column_name[0]
        all_except_first = []
        if len(column_name) > 1:
            all_except_first = column_name[1:]
            chk = 1
        for i in data:
            first_data = str(i[first_key])
            if all_except_first:
                second_data_parts = []
                for j in all_except_first:
                    try:
                        # Get the value and convert to string if not None
                        key_wise_data = str(i[j]) if i[j] is not None else ''
                        if key_wise_data:  # Only add if it's not an empty string
                            second_data_parts.append(key_wise_data)
                    except KeyError:
                        continue  # Skip if key doesn't exist

                if second_data_parts:
                    second_data = '(' + ' {} '.format(separator).join(second_data_parts) + ')'
                else:
                    second_data = first_data  # Fallback to first_data if no valid second_data
            else:
                second_data = first_data

            designation.append({'key': first_data, 'value': first_data + second_data if first_data != second_data else first_data})

    except:
        print('except')
        pass
    
    # designation = list(MEM_usersn.objects.filter(is_active = True).values('MAV_userdesig','MAV_username').order_by('MAV_userdesig'))
    inbox = []
    showing = '0 - 0'
    total = len(inbox)
    div_size = 6
    activity_req = True
    if len(activity) != 0:
        div_size = 4
        activity_req = False
    context = {
        'by_user' :  ms.sender_details(request),
        'div_size':div_size,
        'activity_req':activity_req,
        'own_desig':own_desig,
        'showing':showing,
        'total':total,
        'activity':activity,
        'designation':designation,
        'json_designation':json.dumps(designation),
        'gap':gap,
    }
    return render(request,'mail_server.html', context)

def get_starting_id(msg_id):
    get_starting_id.st_id = getattr(get_starting_id, 'st_id', None)
    message = list(workflow_message_center.objects.filter(msg_id = msg_id).values_list('sender_id',flat = True).distinct())
    for i in message:
        if i != None:
            get_starting_id.st_id = get_starting_id(i)
        elif i == None:
            get_starting_id.st_id = msg_id        
    return get_starting_id.st_id

def get_msg_id(msg_id,lst):
    message = list(workflow_message_center.objects.filter(msg_id = msg_id).values_list('sender_id',flat = True).distinct())
    for i in message:
        if i not in lst and i != None:
            lst.append(i)
            get_msg_id(i,lst)
    return lst

def get_sender_id(msg_id,lst):
    message = list(workflow_message_center.objects.filter(sender_id = msg_id).values_list('msg_id',flat = True).distinct())
    for i in message:
        if i not in lst and i != None:
            lst.append(i)
            get_sender_id(i,lst)
    return lst

def move_designation_to_end(my_list, item):
    if item in my_list:
        my_list.remove(item) 
        my_list.append(item)
    return my_list

def find_relationships(initial_ids):
    relationships = {}
    visited = set()
    queue = deque(initial_ids)

    while queue:
        current_id = queue.popleft()
        
        # Skip already visited IDs
        if current_id in visited:
            continue
        visited.add(current_id)

        # Find parents
        new_parents = workflow_message_center.objects.filter(
            msg_id=current_id, star_flag=True
        ).values_list('sender_id', flat=True)

        for parent in new_parents:
            if parent not in relationships:
                relationships[parent] = set()
            relationships[parent].add(current_id)
            if parent not in visited and parent not in queue:
                queue.append(parent)

        # Find children
        new_children = workflow_message_center.objects.filter(
            sender_id=current_id, star_flag=True
        ).values_list('msg_id', flat=True)

        for child in new_children:
            if child not in relationships:
                relationships[child] = set()
            relationships[current_id].add(child)
            if child not in visited and child not in queue:
                queue.append(child)

    return relationships


def message_search_desc(request):
    if 'q' in request.GET:
        ms = message_settings()
        cuser = request.user.MAV_userid
        query = request.GET.get('q')
        call_type = request.GET.get('call_type')
        workflow = []
        if call_type == 'inbox':
            workflow = list(workflow_message_center.objects.filter(subject__icontains = query,
                    msg_id__in = workflow_message_center_forward.objects.filter(del_flag=False, to_user = ms.sender_details(request), inbox = True).values('msg_id')).values_list(
                    'subject', flat=True
                    ).distinct().order_by('-date','-time'))[:10]

        elif call_type == 'sent':
            workflow = list(workflow_message_center.objects.exclude(type = 2).filter( subject__icontains = query,
                del_flag = False, by_user = ms.sender_details(request), outbox = True).values_list(
                'subject', flat = True 
                ).distinct().order_by('-date','-time'))[:10]

        elif call_type == 'starred':
            starred_msg_ids = set(workflow_message_center.objects.filter(
                Q(by_user=ms.sender_details(request), star_flag=True, del_flag=False) | 
                Exists(
                    workflow_message_center_forward.objects.filter(
                        msg_id=OuterRef('msg_id'),to_user = ms.sender_details(request),
                        star_flag=True,
                        del_flag=False
                    )
                )
            ).values_list('msg_id', flat=True))
            to_remove = []
            for i in starred_msg_ids:  # Convert to list to avoid modifying the set while iterating
                if i not in to_remove:
                    st_id = get_starting_id(i)  # Get the starting ID for the current message ID
                    lst = get_sender_id(st_id, [])  # Get the sender IDs based on the starting ID
                    for j in lst:
                        if j in starred_msg_ids and j != i:
                            to_remove.append(j)

            difference = list(starred_msg_ids - set(to_remove))
            workflow = list(workflow_message_center.objects.filter(subject__icontains = query,
                msg_id__in = difference).values_list(
                'subject', flat=True
                ).distinct().order_by('-date','-time'))[:10]

        elif call_type == 'important':
            starred_msg_ids = set(workflow_message_center.objects.filter(
                Q(by_user=ms.sender_details(request), imp_flag=True, del_flag=False) | 
                Exists(
                    workflow_message_center_forward.objects.filter(
                        msg_id=OuterRef('msg_id'),to_user = ms.sender_details(request),
                        imp_flag=True,
                        del_flag=False
                    )
                )
            ).values_list('msg_id', flat=True))
            to_remove = []
            for i in starred_msg_ids:  # Convert to list to avoid modifying the set while iterating
                if i not in to_remove:
                    st_id = get_starting_id(i)  # Get the starting ID for the current message ID
                    lst = get_sender_id(st_id, [])  # Get the sender IDs based on the starting ID
                    for j in lst:
                        if j in starred_msg_ids and j != i:
                            to_remove.append(j)

            difference = list(starred_msg_ids - set(to_remove))
            workflow = list(workflow_message_center.objects.filter(subject__icontains = query,
                msg_id__in = difference).values_list(
                'subject', flat=True
                ).distinct().order_by('-date','-time'))[:10]
            
        elif call_type == 'trash':
            starred_msg_ids = set(workflow_message_center.objects.filter(
                Q(by_user=ms.sender_details(request), del_flag=True) | 
                Exists(
                    workflow_message_center_forward.objects.filter(
                        msg_id=OuterRef('msg_id'), to_user = ms.sender_details(request),
                        del_flag=True
                    )
                )
            ).values_list('msg_id', flat=True))
            to_remove = []
            for i in starred_msg_ids:  # Convert to list to avoid modifying the set while iterating
                if i not in to_remove:
                    st_id = get_starting_id(i)  # Get the starting ID for the current message ID
                    lst = get_sender_id(st_id, [])  # Get the sender IDs based on the starting ID
                    for j in lst:
                        if j in starred_msg_ids and j != i:
                            to_remove.append(j)

            difference = list(starred_msg_ids - set(to_remove))

            workflow = list(workflow_message_center.objects.filter(subject__icontains = query,
                msg_id__in = difference).values_list(
                'subject', flat=True
                ).distinct().order_by('-date','-time'))[:10]
        return JsonResponse(workflow, safe=False)
    return JsonResponse([], safe=False)


