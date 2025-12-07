from django.db import models
# from django.contrib.auth.models import (
#     AbstractBaseUser)
# from mnpapp import managers
# from django.contrib.auth.models import UserManager
# from django.db.models import CheckConstraint, Q


class mem_rspproposal(models.Model):
    prslno= models.AutoField(primary_key=True)
    finyr = models.CharField(max_length=7)
    requirement = models.CharField(max_length=1)
    rstype = models.CharField(max_length=50,null=True,blank=True)
    allocation = models.CharField(max_length=8,null=True,blank=True)    
    rly = models.ForeignKey('mnpapp.railwayLocationMaster',on_delete=models.CASCADE,blank=True,null=True)
    division= models.CharField(max_length =15, null= True)
    department  = models.ForeignKey('mnpapp.MEM_DEPTMSTN',on_delete=models.CASCADE, null=True)
    category  = models.CharField(max_length=50, null= True,blank=True)
    itemdesc  = models.CharField(max_length=4000, null= True,blank=True)
    itemqty  = models.CharField(max_length=4, null= True,blank=True)
    itemunit  = models.CharField(max_length=6, null= True,blank=True)
    outstandingbalance  = models.CharField(max_length=10, null= True,blank=True)
    consignee= models.CharField(max_length=25, null= True,blank=True)
    location= models.CharField(max_length=50, null= True,blank=True)
    basiccost= models.CharField(max_length=15, null= True,blank=True)
    gst = models.CharField(max_length=6, null= True,blank=True)
    sports = models.CharField(max_length=6, null= True,blank=True)
    enhm = models.CharField(max_length=6, null= True,blank=True)
    dandgcharges = models.CharField(max_length=6, null= True,blank=True)
    misccharges= models.CharField(max_length=15, null= True,blank=True)
    costperunit= models.CharField(max_length=20, null= True,blank=True)
    totalcost= models.CharField(max_length=20, null= True,blank=True)
    outlay= models.CharField(max_length=20, null= True,blank=True)
    justification= models.TextField(null=True,blank=True)
    remarks= models.TextField(null=True,blank=True)
    ror= models.CharField(max_length=3, null= True,blank=True)
    rorremarks = models.TextField(null=True,blank=True)
    filewith = models.CharField(blank=True,null=True,max_length=120)
    fileinitiatedby = models.CharField(blank=True,null=True,max_length=120)
    #### added for workflow
    workflow_status = models.IntegerField(default=0)
    form_status = models.IntegerField(default=0)  
    version = models.IntegerField(default=0)
    ## form_status  version  meaning
    ##   0            0         Draft
    ##   1            0         Finalized
    ##   1          except 0    Revised
    created_by_user = models.ForeignKey('mnpapp.MEM_usersn', models.DO_NOTHING, related_name='created_by_user_rsp')
    created_date = models.DateTimeField(null = True)


class med_rspproposal_attachments(models.Model):
    id = models.AutoField(primary_key=True)
    prslno = models.ForeignKey('mem_rspproposal',on_delete=models.CASCADE)
    title = models.CharField(max_length=250)
    attachments = models.FileField(upload_to='rspproposal/')
    flag = models.CharField(max_length=1,blank=True,null=True)

class mem_rspproposal_version(models.Model):
    prsln_id =  models.BigAutoField(primary_key=True)
    prslno = models.CharField(max_length=13,null=True)
    version = models.IntegerField(default=0)
    revised_by = models.ForeignKey('mnpapp.MEM_usersn', models.DO_NOTHING)
    prsln_data = models.JSONField(null=True)
    prsln_attach_data = models.JSONField(null=True)

class med_rspproposal_trans(models.Model):
    tid=models.AutoField(primary_key=True)
    prslno=models.ForeignKey('mem_rspproposal',on_delete=models.CASCADE)
    tdate=models.DateTimeField()
    fro=models.CharField(blank=True,null=True,max_length=120)
    to=models.CharField(blank=True,null=True,max_length=120)
    action=models.CharField(blank=True,null=True,max_length=20)
    remarks=models.CharField(blank=True,null=True,max_length=1000)
    stateflag=models.CharField(blank=True,null=True,default='0',max_length=1)

###############################


###BULK

from mnpapp.models import HRMS, railwayLocationMaster
#inport below two files 
from django.utils import timezone
# from datetime import timezone


class rsp_bulk_item_detail(models.Model):
        id=models.AutoField(primary_key=True)
        # financial_year=models.ForeignKey('rsp_bulk_prsl_sum', on_delete=models.CASCADE, null=True)
        # date = models.DateTimeField(auto_now=True,null=False)
        # department=models.CharField(max_length=50,null=True)
        department_code=models.ForeignKey('departMast', on_delete=models.CASCADE, null=True)
        rly_unit_code=models.ForeignKey('mnpapp.railwayLocationMaster', on_delete=models.CASCADE, null=True)
        rs_type = models.ForeignKey('rsp_type', to_field='rsp_class', on_delete=models.CASCADE, null=True)   
        # rs_type=models.CharField(max_length=20,null=True) # FK OF RSTYPE
        alloc=models.ForeignKey('mem_rspallocation', on_delete=models.CASCADE, null=True) # FK OF ALLOC
        desc=models.TextField(null = True)
        quantity=models.IntegerField(max_length=6,null=True) # LENGTH=10
        unit=models.ForeignKey('unit', on_delete=models.CASCADE, null=True)# FK OF UNIT MASTER
        cost=models. DecimalField(max_digits=14 ,decimal_places = 2,null= True)
        justification=models.TextField(null = True)
        req_type=models.CharField(max_length=50,null=True)
        file = models.ImageField(null=True, blank=True, upload_to='files/')
        deleteflag=models.BooleanField(default=False)
        created_by=models.CharField(max_length=50,null=True)
        status=models.CharField(max_length=10,null=True) #SPARE
        created_on=models.DateTimeField(max_length=20,null=True) #1ST TIME 
        # bulk_ind_no = models.CharField(max_length=10, null=True) 
        proposal_id=models.  ForeignKey('rsp_bulk_prsl_sum', on_delete=models.CASCADE, null=True) 
        modified_on=models.DateTimeField(max_length=20,null=True)
        modified_by=models.CharField(max_length=50,null=True)
        hrms_reference = models.ForeignKey(HRMS, on_delete=models.SET_NULL, null=True)

        def save(self, *args, **kwargs):
            # Concatenate ipas_employee_id and hrms_employee_id
            if self.hrms_reference:
                self.modified_by = f"{self.hrms_reference.ipas_employee_id}-{self.hrms_reference.hrms_employee_id}"
            # if not self.proposal_id:
            #     self.proposal_id = self.generate_proposal_id()
            super().save(*args, **kwargs)


class rsp_bulk_prsl_sum(models.Model):
        proposal_id = models.CharField(max_length=6, primary_key=True)
        # proposal_id=models.AutoField(primary_key=True)
        financial_year=models.CharField(max_length=10, null = True)
        # PROPOSAL NO UNIQUE 
        # bulk_ind_no=models.ForeignKey('rsp_bulk_indent_sum', on_delete=models.CASCADE, null=True)
        date = models.DateField(auto_now=True,null=False)
        no_of_items=models.IntegerField(max_length=50,null=True)
        status=models.CharField(max_length=20,null=True)
        deleteflag=models.BooleanField(default=False)
        created_by_id=models.CharField(max_length=50,null=True)
        created_by_emp=models.CharField(max_length=50,null=True)
        created_on=models.DateTimeField(max_length=20,null=True)
        modified_by=models.CharField(max_length=50,null=True)
        modified_on=models.DateTimeField(max_length=20,null=True)
        pending_with_id=models.CharField(max_length=20,null=True)
        pending_with_emp=models.CharField(max_length=20,null=True)
        hrms_reference = models.ForeignKey(HRMS, on_delete=models.SET_NULL, null=True)
        
        ##########  added
        created_by_user = models.ForeignKey('mnpapp.MEM_usersn', models.DO_NOTHING, related_name='created_by_user_bi')
        id_key =  models.PositiveIntegerField(unique=True, editable=False)
        workflow_status = models.IntegerField(default=0)
        form_status = models.IntegerField(default=0)

        totalcost= models.CharField(max_length=20, null= True,blank=True)
        rly = models.ForeignKey('mnpapp.railwayLocationMaster',on_delete=models.CASCADE,blank=True,null=True)

        def save(self, *args, **kwargs):
            # self.status = 'final'
            if not self.created_on:
                self.created_on = timezone.now()
            self.modified_on = timezone.now()

            if self.hrms_reference:
                self.created_by_id = self.hrms_reference.ipas_employee_id
                self.created_by_emp = self.hrms_reference.hrms_employee_id
                self.pending_with_emp = self.hrms_reference.hrms_employee_id
            if self.id_key is None:
                max_value = rsp_bulk_prsl_sum.objects.aggregate(models.Max('id_key'))['id_key__max']
                self.id_key = (max_value or 0) + 1 
            super().save(*args, **kwargs)



class unit(models.Model):
    id = models.AutoField(primary_key=True)
    unit_type =  models.CharField(max_length=10,null=True)
    created_by = models.CharField(max_length=50,null=True)
    created_on = models.CharField(max_length=10,null=True)
    modified_by = models.CharField(max_length=50,null=True)
    modified_on = models.CharField(max_length=10,null=True)
    delete_flag = models.BooleanField(default=False)

    def __str__(self):
        return self.unit_type

class rsp_type(models.Model):
    id = models.AutoField(primary_key=True, serialize=False)
    rsp_class = models.CharField(max_length=50, null=True, unique=True)
    rsp_type_description = models.CharField(max_length=50, null=True)
    user_id = models.CharField(max_length=10, null=True)
    user_id_so = models.CharField(max_length=10, null=True)

    def __str__(self):
        return self.rsp_class


class departMast(models.Model):
    department_code=models.CharField(max_length=10, primary_key=True)
    department_name=models.CharField(max_length=50, null=True)
    department=models.CharField(max_length=10, null=True)

    def __str__(self):
        return self.department_code


class mem_rspallocation(models.Model):
    alloc_code=models.CharField(max_length=10, primary_key = True)
    allocation=models.CharField(max_length=50, null=True)

    def __str__(self):
        return self.allocation
    


###MISC 

from mnpapp.models import HRMS, railwayLocationMaster

class misc_rsp_bulk_item_detail(models.Model):
        id=models.AutoField(primary_key=True)
        # financial_year=models.ForeignKey('rsp_bulk_prsl_sum', on_delete=models.CASCADE, null=True)
        # date = models.DateTimeField(auto_now=True,null=False)
        # department=models.CharField(max_length=50,null=True)
        department_code=models.ForeignKey('misc_departMast', on_delete=models.CASCADE, null=True)
        rly_unit_code=models.ForeignKey('mnpapp.railwayLocationMaster', on_delete=models.CASCADE, null=True)
        rs_type = models.ForeignKey('rsp_cat', on_delete=models.CASCADE, null=True)
        # rs_type = models.ForeignKey('misc_rsp_type', to_field='rsp_class', on_delete=models.CASCADE, null=True)   
        # rs_type=models.CharField(max_length=20,null=True) # FK OF RSTYPE
        alloc=models.ForeignKey('misc_mem_rspallocation', on_delete=models.CASCADE, null=True) # FK OF ALLOC
        desc=models.TextField(null = True)
        quantity=models.IntegerField(max_length=6,null=True) # LENGTH=10
        unit=models.ForeignKey('misc_unit', on_delete=models.CASCADE, null=True)# FK OF UNIT MASTER
        cost=models. DecimalField(max_digits=14 ,decimal_places = 2,null= True)
        justification=models.TextField(null = True)
        req_type=models.CharField(max_length=50,null=True)
        category = models.ForeignKey('rsp_sub_cat', on_delete=models.CASCADE, null=True)  # Foreign key on sub_cat_code
        # category=models.ForeignKey('Misc_rsp_category', to_field='cat_name', on_delete=models.CASCADE, null=True )
        # category = models.ForeignKey('Misc_rsp_category', on_delete=models.CASCADE)
        file = models.ImageField(null=True, blank=True, upload_to='files/')
        deleteflag=models.BooleanField(default=False)
        created_by=models.CharField(max_length=50,null=True)
        status=models.CharField(max_length=10,null=True) #SPARE
        created_on=models.DateTimeField(max_length=20,null=True) #1ST TIME 
        # bulk_ind_no = models.CharField(max_length=10, null=True) 
        proposal_id=models.ForeignKey('misc_rsp_bulk_prsl_sum', on_delete=models.CASCADE, null=True) 
        modified_on=models.DateTimeField(max_length=20,null=True)
        modified_by=models.CharField(max_length=50,null=True)
        hrms_reference = models.ForeignKey(HRMS, on_delete=models.SET_NULL, null=True)

        def save(self, *args, **kwargs):
            # Concatenate ipas_employee_id and hrms_employee_id
            if self.hrms_reference:
                self.modified_by = f"{self.hrms_reference.ipas_employee_id}-{self.hrms_reference.hrms_employee_id}"
            # if not self.proposal_id:
            #     self.proposal_id = self.generate_proposal_id()
            super().save(*args, **kwargs)

    

class misc_rsp_bulk_prsl_sum(models.Model):
        proposal_id = models.CharField(max_length=6, primary_key=True)
        # proposal_id=models.AutoField(primary_key=True)
        financial_year=models.CharField(max_length=10, null = True)
        # PROPOSAL NO UNIQUE 
        # bulk_ind_no=models.ForeignKey('rsp_bulk_indent_sum', on_delete=models.CASCADE, null=True)
        date = models.DateField(auto_now=True,null=False)
        no_of_items=models.IntegerField(max_length=50,null=True)
        status=models.CharField(max_length=20,null=True)
        deleteflag=models.BooleanField(default=False)
        created_by_id=models.CharField(max_length=50,null=True)
        created_by_emp=models.CharField(max_length=50,null=True)
        created_on=models.DateTimeField(max_length=20,null=True)
        modified_by=models.CharField(max_length=50,null=True)
        modified_on=models.DateTimeField(max_length=20,null=True)
        pending_with_id=models.CharField(max_length=20,null=True)
        pending_with_emp=models.CharField(max_length=20,null=True)
        hrms_reference = models.ForeignKey(HRMS, on_delete=models.SET_NULL, null=True)
        ##########  added
        created_by_user = models.ForeignKey('mnpapp.MEM_usersn', models.DO_NOTHING, related_name='created_by_user_misc')
        id_key =  models.PositiveIntegerField(unique=True, editable=False)
        workflow_status = models.IntegerField(default=0)
        form_status = models.IntegerField(default=0)

        totalcost= models.CharField(max_length=20, null= True,blank=True)
        rly = models.ForeignKey('mnpapp.railwayLocationMaster',on_delete=models.CASCADE,blank=True,null=True)

        def save(self, *args, **kwargs):
            # self.status = 'final'
            if not self.created_on:
                self.created_on = timezone.now()
            self.modified_on = timezone.now()

            if self.hrms_reference:
                self.created_by_id = self.hrms_reference.ipas_employee_id
                self.created_by_emp = self.hrms_reference.hrms_employee_id
                self.pending_with_emp = self.hrms_reference.hrms_employee_id
            if self.id_key is None:
                max_value = misc_rsp_bulk_prsl_sum.objects.aggregate(models.Max('id_key'))['id_key__max']
                self.id_key = (max_value or 0) + 1 
            super().save(*args, **kwargs)



class misc_unit(models.Model):
    id = models.AutoField(primary_key=True)
    unit_type =  models.CharField(max_length=10,null=True)
    created_by = models.CharField(max_length=50,null=True)
    created_on = models.CharField(max_length=10,null=True)
    modified_by = models.CharField(max_length=50,null=True)
    modified_on = models.CharField(max_length=10,null=True)
    delete_flag = models.BooleanField(default=False)

    def __str__(self):
        return self.unit_type

class misc_rsp_type(models.Model):
    id = models.AutoField(primary_key=True, serialize=False)
    rsp_class = models.CharField(max_length=50, null=True, unique=True)
    rsp_type_description = models.CharField(max_length=50, null=True)
    user_id = models.CharField(max_length=10, null=True)
    user_id_so = models.CharField(max_length=10, null=True)

    def __str__(self):
        return self.rsp_class


class misc_departMast(models.Model):
    department_code=models.CharField(max_length=10, primary_key=True)
    department_name=models.CharField(max_length=50, null=True)
    department=models.CharField(max_length=10, null=True)

    def __str__(self):
        return self.department_code


class misc_mem_rspallocation(models.Model):
    alloc_code=models.CharField(max_length=10, primary_key = True)
    allocation=models.CharField(max_length=50, null=True)

    def __str__(self):
        return self.allocation



class rsp_cat(models.Model):
    cat_code = models.AutoField(primary_key=True)
    class_name = models.CharField(max_length=50, null=True)
    class_code = models.ForeignKey('misc_rsp_type', on_delete=models.CASCADE, null=True)
    cat_desc = models.CharField(max_length=255, null=True)
    deleteflag = models.BooleanField(default=False)
    created_by = models.CharField(max_length=50, null=True)
    created_on = models.DateTimeField(max_length=20, null=True)
    modified_on = models.DateTimeField(max_length=20, null=True)
    modified_by = models.CharField(max_length=50, null=True)

    def __str__(self):
        return self.cat_desc  


class rsp_sub_cat(models.Model):
	sub_cat_code=models.AutoField(primary_key=True)
	cat_code=models.ForeignKey('rsp_cat', on_delete=models.CASCADE, null=True)
	class_code=models.ForeignKey('misc_rsp_type', on_delete=models.CASCADE, null=True)
	desc=models.CharField(max_length=255,null=True)
	assembly_type=models.CharField(max_length=255,null=True)
	unique_id=models.CharField(max_length=10, null=True)
	deleteflag=models.BooleanField(default=False)
	created_by=models.CharField(max_length=50,null=True)
	created_on=models.DateTimeField(max_length=20,null=True)
	modified_on=models.DateTimeField(max_length=20,null=True)
	modified_by=models.CharField(max_length=50,null=True)



