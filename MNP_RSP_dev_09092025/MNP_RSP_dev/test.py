if post_type == 'saveDataChangedSelf':
            msg = 'Please contact superadmin'
            pre_chargetype = request.POST.get('pre_chargetype')
            designation = request.POST.get('designation')
            pre_email = request.POST.get('pre_email')
            pre_contact = request.POST.get('pre_contact')
            pre_minlevel = request.POST.get('pre_minlevel')
            pre_maxlevel = request.POST.get('pre_maxlevel')
            pre_station = request.POST.get('pre_station')
            pre_place = request.POST.get('pre_place')
            pre_department = request.POST.get('pre_department')
            pre_reporting_officer = request.POST.get('pre_reporting_officer')
            pre_remarks = request.POST.get('pre_remarks')
            edit_forward_to_officer = request.POST.get('edit_forward_to_officer')
            if edit_forward_to_officer == '':
                edit_forward_to_officer = None
            

            if pre_reporting_officer is not None or pre_reporting_officer != '':
                reporting_officer = list(models.MED_LVLDESG.objects.filter(MAVDESG = pre_reporting_officer).values('MAADESGCODE'))
                if len(reporting_officer) > 0:
                    pre_reporting_officer = reporting_officer[0]['MAADESGCODE']
                else:
                    pre_reporting_officer = None
            else:
                    pre_reporting_officer = None

            if models.MED_LVLDESG.objects.filter(~Q(MAVDESG = designation), MAVOFCLMAILID = pre_email).exists():
                msg = 'e-mail id is already used with another designation, Request cannot be processed' 

            elif models.MED_LVLDESG.objects.filter(~Q(MAVDESG = designation), MAVCONTNUM = pre_contact, MAVSTTS = 'P').exists():
                msg = 'Contact number is already used with another designation, Request cannot be processed'

            elif models.MED_LVLDESG.objects.filter(MAVDESG=designation,MAIRLYUNIT=pre_place,MAVDEPTCODE=pre_department,MAVSTTNNAME=pre_station,MAVCONTNUM=pre_contact,MAVOFCLMAILID=pre_email,
                        MAVSTTS = pre_chargetype,MAIPC7LVLMIN=pre_minlevel,MAIPCLVLMAX=pre_maxlevel,MAVPARDESGCODE=pre_reporting_officer).exists():
                msg = 'All the field having the previous value only, Request cannot be processed'
            
            elif models.designation_Change_Request.objects.filter(status='Forwarded',request_type='Modification',desigination=designation).exists():
                msg = 'Request already exist, pull back the existing request to give new request' 
            
            else:
                prevData = list(models.MED_LVLDESG.objects.filter(MAVDESG = designation).values())
                designation_Change_Request.objects.create(request_by=cuser,request_date=datetime.now(),request_remarks=pre_remarks,desigination=designation,status='Forwarded',request_type='Modification',
                    prev_charge = prevData[0]['MAVSTTS'],prev_parent_desig_code = prevData[0]['MAVPARDESGCODE'],prev_department_code_id=prevData[0]['MAVDEPTCODE_id'],prev_rly_unit_id=prevData[0]['MAIRLYUNIT_id'],prev_contactnumber=prevData[0]['MAVCONTNUM'],prev_official_email_ID=prevData[0]['MAVOFCLMAILID'],prev_station_name=prevData[0]['MAVSTTNNAME'],prev_maxlevel=prevData[0]['MAIPC7LVLMIN'],prev_minlevel=prevData[0]['MAIPCLVLMAX'],
                    forward_to_officer = edit_forward_to_officer,
                    current_charge = pre_chargetype,
                    current_parent_desig_code=pre_reporting_officer,current_department_code_id=pre_department,current_rly_unit_id=pre_place,current_contactnumber=pre_contact,current_official_email_ID=pre_email,current_station_name=pre_station,current_maxlevel=pre_maxlevel,current_minlevel=pre_minlevel)
                
                record_id = list(designation_Change_Request.objects.values('record_id').order_by('-record_id'))[0]['record_id']
                pullBackRemark = 'Self Accepted'
                msg = ''
                if models.designation_Change_Request.objects.filter(record_id=record_id,status='Forwarded').exists():
                    password = 'Admin@123'
                    act_data = list(models.designation_Change_Request.objects.filter(record_id=record_id).values())
                    
                    if act_data[0]['request_type'] != 'New':

                        if act_data[0]['current_parent_desig_code'] is not None:
                            reporting_officer_new_joining = act_data[0]['current_parent_desig_code']
                        else:
                            reporting_officer_new_joining = None

                        prev_details =list(models.MED_LVLDESG.objects.filter(MAVDESG = act_data[0]['desigination']).values())
                        div_id_id=list(railwayLocationMaster.objects.filter(rly_unit_code=act_data[0]['current_rly_unit_id']).values('parent_rly_unit_code','location_type'))
                        if len(div_id_id) > 0:
                            hq_id_id = act_data[0]['current_rly_unit_id']
                            div_id_id = None
                        else:
                            hq_id_id=list(railwayLocationMaster.objects.filter(rly_unit_code=act_data[0]['current_rly_unit_id']).values('parent_rly_unit_code','location_type'))
                            
                            if hq_id_id[0]['location_type'] in ['DIV','WS']:
                                div_id_id = act_data[0]['current_rly_unit_id']
                            else:
                                div_id_id = None
                            hq_id_id = hq_id_id[0]['parent_rly_unit_code']
                            

                        models.MED_LVLDESG.objects.filter(MAVDESG = act_data[0]['desigination']).update(MAVMDFDBY=cuser,MAVDEPTCODE = act_data[0]['current_department_code_id'],
                        MAVSTTS = pre_chargetype,MAVPARDESGCODE = reporting_officer_new_joining,MAIRLYUNIT=act_data[0]['current_rly_unit_id'],hq_id_id=hq_id_id,div_id_id=div_id_id,
                        MAIPC7LVLMIN=act_data[0]['current_minlevel'],MAIPCLVLMAX=act_data[0]['current_maxlevel'],
                        MAVCONTNUM=act_data[0]['current_contactnumber'],MAVOFCLMAILID=act_data[0]['current_official_email_ID'],MAVSTTNNAME=act_data[0]['current_station_name'])
   
                        models.designation_Change_Request.objects.filter(record_id=record_id).update(action_by=cuser,action_date=datetime.now(),action_remarks=pullBackRemark,status='Accepted')
                        msg = 'Successfully Accepted the Modification'
                    else:
                        if models.MED_LVLDESG.objects.filter(MAVDESG = act_data[0]['desigination']).exists():
                            msg = 'Designation already present'
                        else:
                            if act_data[0]['current_parent_desig_code'] is not None:
                                reporting_officer_new_joining = act_data[0]['current_parent_desig_code']
                            else:
                                reporting_officer_new_joining = None

                            prev_details =list(models.MED_LVLDESG.objects.filter(MAVDESG = act_data[0]['desigination']).values())
                            st_post = act_data[0]['desigination'].split('/')[0]
                            data = list(Post_master.objects.filter(post_code=st_post).values('category','pc7_levelmin','pc7_levelmax','department_code_id'))
                            
                            if len(data)>0:
                                category = data[0]['category']
                            else:
                                if st_post == 'SSE':
                                    category = st_post
                                else:
                                    category = None

                            
                            id = list(models.MED_LVLDESG.objects.values('MAADESGCODE').order_by('-MAADESGCODE'))
                            if len(id)>0:
                                id = id[0]['MAADESGCODE'] + 1
                            else:
                                id = 1

                            get_department_name = list(models.MEM_DEPTMSTN.objects.filter(MABDELTFLAG = False,MACDEPTCODE=act_data[0]['current_department_code_id']).values('MAVDEPTNAME').order_by('MAVDEPTNAME'))
                            if len(get_department_name)>0:
                                get_department_name = get_department_name[0]['MAVDEPTNAME']
                            else:
                                get_department_name = None

                           
                            div_id_id=list(railwayLocationMaster.objects.filter(rly_unit_code=act_data[0]['current_rly_unit_id']).values('parent_rly_unit_code','location_type'))
                            if len(div_id_id) > 0:
                                hq_id_id = act_data[0]['current_rly_unit_id']
                                div_id_id = None
                            else:
                                hq_id_id=list(railwayLocationMaster.objects.filter(rly_unit_code=act_data[0]['current_rly_unit_id']).values('parent_rly_unit_code','location_type'))
                                
                                if hq_id_id[0]['location_type'] in ['DIV','WS']:
                                    div_id_id = act_data[0]['current_rly_unit_id']
                                else:
                                    div_id_id = None
                                hq_id_id = hq_id_id[0]['parent_rly_unit_code']

                            models.MED_LVLDESG.objects.create(hq_id_id=hq_id_id,div_id_id=div_id_id,MAADESGCODE = id,MATEFCTDATE=datetime.now(),MAVDLVL=category,
                                MAVSTTS = pre_chargetype,MAVDESG = act_data[0]['desigination'],MAVMDFDBY=cuser,
                                MAVDEPTCODE_id = act_data[0]['current_department_code_id'],MAVDEPT = get_department_name,
                            MAVPARDESGCODE = reporting_officer_new_joining,MAIRLYUNIT_id=act_data[0]['current_rly_unit_id'],
                            MAIPC7LVLMIN=act_data[0]['current_minlevel'],MAIPCLVLMAX=act_data[0]['current_maxlevel'],
                            MAVCONTNUM=act_data[0]['current_contactnumber'],MAVOFCLMAILID=act_data[0]['current_official_email_ID'],
                            MAVSTTNNAME=act_data[0]['current_station_name'])

                            models.designation_Change_Request.objects.filter(record_id=record_id).update(action_by=cuser,action_date=datetime.now(),action_remarks=pullBackRemark,status='Accepted')
                            msg = 'Successfully Accepted the New Designation'

                else:
                    msg = 'Failed to Accept'

                msg = 'success'

            return JsonResponse(msg, safe = False)
        