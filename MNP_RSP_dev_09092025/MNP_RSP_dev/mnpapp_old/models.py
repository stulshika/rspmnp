from django.db import models
from django.contrib.auth.models import (
    AbstractBaseUser)
from mnpapp import managers
from django.contrib.auth.models import UserManager
from django.db.models import CheckConstraint, Q


# Create your models here.





class HRMS(models.Model):
    ipas_employee_id=models.CharField(max_length=15,null=False)    
    hrms_employee_id=models.CharField(primary_key=True,max_length=6,null=False)
    employee_first_name=models.CharField(max_length=150,null=True)
    employee_middle_name=models.CharField(max_length=150,null=True)
    employee_last_name=models.CharField(max_length=150,null=True)
    date_of_birth=models.DateField(null=True)
    appointment_date=models.DateField(null=True)
    superannuation_date=models.DateField(null=True)    
    gender=models.CharField(max_length=1,null=True)
    community_sr=models.CharField(max_length=3,null=True)
    service_status=models.CharField(max_length=50,null=True)
    billunit=models.CharField(max_length=7,null=True)
    railway_group=models.CharField(max_length=1,null=True)
    current_zone=models.CharField(max_length=10,null=True)
    current_unit_division=models.CharField(max_length=80,null=True)
    rltype=models.CharField(max_length=20,null=True)
    current_place=models.CharField(max_length=100,null=True)
    department=models.CharField(max_length=50,null=True)
    sub_department=models.CharField(max_length=50,null=True)
    designation=models.CharField(max_length=300,null=True) 
    paylevel=models.CharField(max_length=4,null=True)
    official_mobile_no=models.CharField(max_length=10,null=True)
    official_email_id=models.CharField(max_length=50,null=True)
    txn_timestamp=models.DateTimeField(null=True)



class MED_ALCNN(models.Model):
    MAVALCNCODE = models.CharField(primary_key=True,max_length =2)
    MAVALCN = models.CharField(max_length =20,null=True)
    MAVHIALCN = models.CharField(max_length =20,null=True)

class MED_ABC(models.Model):
    MAIYEAR =  models.IntegerField(max_length=5, null = True)
    MAVPRSLNO = models.CharField(max_length=13, null = True)
    MADMCNAME= models.DateTimeField(max_length=25, null = True)
    MADMCNAME= models.DateTimeField(max_length=25, null = True)
    MADCNSEID= models.DateTimeField(max_length=25, null = True)
    MADRLY= models.DateTimeField(max_length=25, null = True)
    MAVRAILCODE= models.CharField(max_length=2, null = True)
    MADIDNTSBMT= models.DateTimeField(max_length=25, null = True)
    MADIDNTSBMTDATETIME= models.DateTimeField(max_length=25, null = True)
    MADIDNTNO= models.DateTimeField(max_length=25, null = True)
    MAIKEYNO= models.IntegerField(max_length=6, null = True)
    MADDATETIMETCRCMDACPT= models.DateTimeField(max_length=25, null = True)
    MADORDRCMPT= models.DateTimeField(max_length=25, null = True)
    MAVPONO= models.CharField(max_length=30, null = True)
    MADPOISUD= models.DateTimeField(max_length=25, null = True)
    MADDATETIMEPOISUD= models.DateTimeField(max_length=25, null = True)
    MADCMSNCODE= models.DateTimeField(max_length=25, null = True)
    MADDSPCCMPT= models.DateTimeField(max_length=25, null = True)
    MADDSPCDONE= models.DateTimeField(max_length=25, null = True)
    MADDATETIMEDSPCCMPT= models.DateTimeField(max_length=25, null = True)
    MADTCCMPT= models.DateTimeField(max_length=25, null = True)
    MADDLVRCMPT= models.DateTimeField(max_length=25, null = True)
    MADDATETIMEDLVRCMPT= models.DateTimeField(max_length=25, null = True)
    MADMCMSNCMPT= models.DateTimeField(max_length=25, null = True)
    MADDATETIMECMSNCMPT= models.DateTimeField(max_length=25, null = True)
    MADUSERID= models.DateTimeField(max_length=25, null = True)
    MADPURCFROM= models.DateTimeField(max_length=25, null = True)
    MADGADRGSBMT= models.DateTimeField(max_length=25, null = True)
    MADGADRGAPRV= models.DateTimeField(max_length=25, null = True)
    MADTNDR= models.DateTimeField(max_length=25, null = True)
    MASDATETIMETNDRFLTD= models.DateTimeField(max_length=25, null = True)
    MASDATETIMETRRCVD= models.DateTimeField(max_length=25, null = True)
    MADDATETIMETRCMPT= models.DateTimeField(max_length=25, null = True)
    MADTCMTNG= models.DateTimeField(max_length=25, null = True)
    MADDATETIMETCMTNG= models.DateTimeField(max_length=25, null = True)
    MADLOAISUD= models.DateTimeField(max_length=25, null = True)
    MADDATETIMELOAISUD= models.DateTimeField(max_length=25, null = True)
    MADDATETIMEDP= models.DateTimeField(max_length=25, null = True)
    MADTNDROPND= models.DateTimeField(max_length=25, null = True)
    MADDATETIMETNDROPND= models.DateTimeField(max_length=25, null = True)
    MADDROPREALIVE= models.DateTimeField(max_length=25, null = True)
    MADIDNTMOV= models.DateTimeField(max_length=25, null = True)

class MED_YEARMAST(models.Model):
    MAAFINYEARID = models.AutoField(primary_key=True)
    MACFINYEAR =  models.CharField(max_length=7, null = True)
    MAMFROMMNTHFROMYEAR = models.CharField(max_length=8)
    MAMTOMNTHTOYEAR = models.CharField(max_length=8)

class MEM_DEPTMSTN(models.Model):
    MACDEPTCODE = models.CharField(primary_key=True, max_length =10)
    MAVDEPTNAME=models.CharField(null = True,max_length =50, blank=True,unique=True)
    MAIRLYUNITCODEID=models.IntegerField(max_length=25, null=True)
    MABDELTFLAG=models.BooleanField(default=False,null=True)
    MAVMDFDBY = models.CharField( max_length=20, blank=True, null=True)
    MATMDFDON=models.DateTimeField(auto_now=True, null=True)
    MATCRTDON=models.DateTimeField(auto_now_add=True,null=True)
    MAVDEPT = models.CharField(null=True, max_length =10,blank=False)

class MED_CFMWONLN(models.Model):
    MAVMACHINEID = models.CharField(max_length =10,null=True)
    MAVMACHINENAME = models.CharField(max_length =100,null=True)
    MAVOFCR = models.CharField(max_length=20, null=True)
    MAVSPFNNO = models.CharField(max_length=100,null=True)
    MAVDOCADDR = models.CharField( max_length=100, null=True)
    MAVSPECYEAR = models.DateTimeField(max_length=5, null=True)
    MAVMDESC1 = models.DateTimeField(max_length=100,null=True)
    MAVMDESC2 = models.CharField(max_length=100,null=True)
    MAVCPCT1 = models.CharField(max_length=100,null=True)
    MAVCPCT2 = models.CharField(max_length=100,null=True)
    MAFCOST0809 = models.FloatField(max_length=(12,2),null=True)
    MAFCOST0708 = models.FloatField(max_length=(12,2),null=True)
    MAIISUPDT = models.IntegerField(null=True, blank=False)
    MADUPDATETIME = models.DateTimeField(max_length =25,blank=False)
    MAISTTS = models.CharField(max_length =1,blank=False,null=True)

class MED_PRSLCOST(models.Model):
    MAVFINYEAR = models.CharField(max_length =7,null=True)
    MANPRSNNO = models.CharField(max_length =13,null=True)
    MANVRSNNO = models.IntegerField(max_length =2,null=True)
    MANCPCODE = models.IntegerField(max_length=3, null=True)
    MANCPAMNT = models.FloatField(max_length=(12,2),null=True)
    MANCPPER = models.FloatField( max_length=(10,2), null=True)

class MEM_COSTPRMT(models.Model):
    MAICOSTPRMTCODE = models.CharField(max_length =7,null=True)
    MAVCOSTPRMTNAME = models.CharField(max_length =13,null=True)
    MAVCOSTPRMTPERFIX = models.CharField(max_length =1,null=True)
    MANCPCODE = models.IntegerField(max_length=3, null=True)
    MAFAMNT = models.FloatField(max_length=(9,4),null=True)
    MAVHICOSTPRMTNAME = models.CharField( max_length=50, null=True)

class MED_CTGY(models.Model):
    MACCATCODE = models.CharField(max_length =1,null=True)
    MAVCATNAME = models.CharField(max_length =30,null=True)
    MAVHICATNAME = models.CharField(max_length=30, null=True)

class MED_PRSLRORN(models.Model):
    MAIROWN = models.IntegerField(max_length =5,null=True)
    MAIFINYEAR =  models.CharField(max_length=5, null = True)
    MAVPRSLNO = models.CharField(max_length=13, null = True)
    MANVRSNNO=  models.DecimalField(max_digits= 2,decimal_places=0, null = True)
    MARRORPER= models.DecimalField(max_digits=5,decimal_places=2, null = True)
    MATRORDETL= models.TextField(max_length=50, null = True )
    MATHRORDETL=models.TextField(max_length=50, null=True)
    
class MED_PRSLRORN_DRAFT(models.Model):
    MAIROWN = models.IntegerField(max_length =5,null=True)
    MAIFINYEAR =  models.CharField(max_length=5, null = True)
    MAVPRSLNO = models.CharField(max_length=13, null = True)
    MANVRSNNO=  models.DecimalField(max_digits= 2,decimal_places=0, null = True)
    MARRORPER= models.DecimalField(max_digits=5,decimal_places=2, null = True)
    MATRORDETL= models.TextField(max_length=50, null = True )
    MATHRORDETL=models.TextField(max_length=50, null=True)


class MED_PRSLJSTN(models.Model):
    MAIROWN = models.IntegerField(max_length =5,null=True)
    MAVPRSLNO = models.CharField(max_length=13, null = True)
    MAIFINYEAR =  models.CharField(max_length=5, null = True)
    MANVRSNNO=  models.DecimalField(max_digits= 2,decimal_places=0, null = True)
    MATJSFN= models.TextField(max_length=150,null=True)
    MATHIJSFN= models.TextField(max_length=150,null=True)
    DLTFLAG = models.BooleanField(default=False)

class MED_ERORTBLE(models.Model):
    MABLOGNUM=models.BigAutoField(primary_key=True)
    MAVFUNNAME=models.CharField(max_length=255,null=True,blank=True)
    MAVUSERID=models.CharField(max_length=40,null=True,blank=True)
    MATERORDTLS=models.TextField(null=True,blank=True)
    MADERORDATE=models.DateField(auto_now_add=True)

    class meta:
         db_table="MED_ERORTBLE"





#class Level_Desig(models.Model):
#    designation_code=models.AutoField(primary_key=True)  
#    designation=models.CharField(max_length=100,null=True) 
#    department=models.CharField(max_length=50,null=True)    
#    department_code=models.ForeignKey('MEM_DEPTMSTN', on_delete=models.CASCADE, null=True )
#    effectdate=models.DateTimeField(auto_now=True, null=True)
#    parent_desig_code= models.CharField(max_length=15,null=True)
#    rly_unit=models.ForeignKey('railwayLocationMaster', on_delete=models.CASCADE, null=True)
#    pc7_levelmin = models.IntegerField(null=True, blank=True)
#    pc7_levelmax = models.IntegerField(null=True, blank=True)
#    modified_by = models.CharField( max_length=20, blank=True, null=True)
#    desig_user = models.CharField(max_length=50,null=True)
#    status= models.CharField( max_length=2, blank=True, null=True)
#    empno=models.CharField(max_length=20,null=True)
#    d_level=models.CharField( max_length=10, blank=True, null=True)
#    contactnumber=models.CharField(max_length=10, blank=True, null=True)
#    official_email_ID=models.CharField(max_length=50, blank=True, null=True)
#    head_flag = models.IntegerField(null=True, blank=True)
#    user_role =models.CharField(max_length=20, null=True)
#    delete_flag=models.BooleanField(default=False)
#    my_guest=models.IntegerField(null=True)
#    station_name = models.CharField(max_length=100,null=True)




class MED_LVLDESG(models.Model):
    MAADESGCODE=models.AutoField(primary_key=True)  
    MAVDESG=models.CharField(max_length=100,null=True) 
    MAVDEPT=models.CharField(max_length=50,null=True)    
    MAVDEPTCODE=models.ForeignKey('MEM_DEPTMSTN', on_delete=models.CASCADE, null=True )
    MATEFCTDATE=models.DateTimeField(auto_now=True, null=True)
    MAVPARDESGCODE= models.CharField(max_length=15,null=True)
    MAIRLYUNIT=models.ForeignKey('railwayLocationMaster', on_delete=models.CASCADE, null=True)
    MAIPC7LVLMIN= models.IntegerField(null=True, blank=True)
    MAIPCLVLMAX= models.IntegerField(null=True, blank=True)
    MAVMDFDBY= models.CharField( max_length=20, blank=True, null=True)
    MAVDESGUSER= models.CharField(max_length=50,null=True)
    MAVSTTS= models.CharField( max_length=2, blank=True, null=True)
    MAVEMPNUM=models.CharField(max_length=20,null=True)
    MAVDLVL=models.CharField( max_length=10, blank=True, null=True)
    MAVCONTNUM=models.CharField(max_length=10, blank=True, null=True)
    MAVOFCLMAILID=models.CharField(max_length=50, blank=True, null=True)
    MAIHEADFLAG= models.IntegerField(null=True, blank=True)
    MAVUSERROLE=models.CharField(max_length=20, null=True)
    MABDELTFLAG=models.BooleanField(default=False)
    MAIMYGST=models.IntegerField(null=True)
    MAVSTTNNAME= models.CharField(max_length=100,null=True)
    hq_id = models.ForeignKey('railwayLocationMaster',related_name="hq_id", on_delete=models.PROTECT, null=True)
    div_id = models.ForeignKey('railwayLocationMaster',related_name="div_id", on_delete=models.PROTECT, null=True)







class MED_usergrpn(models.Model):
    MAV_usergrpcode = models.CharField(max_length=1,primary_key=True)
    MAV_usergrpname = models.CharField(max_length=10,null=True)

# class MED_userlvls(models.Model):
#     MAV_userlvlcode = models.CharField(max_length=2,primary_key=True)
#     MAV_userlvlname = models.CharField(max_length=30,null= True)

# class MED_deptmstn(models.Model):
#     MAC_deptcode = models.CharField(max_length=3,primary_key=True)
#     MAV_deptdesc = models.CharField(max_length=35,null=True)
#     MAV_railprounit = models.CharField(max_length=1,null=True)
#     MAV_hideptdesc = models.CharField(max_length=35,null=True)



  
class MED_rlymstr(models.Model):
    MAV_rlycode =models.CharField(max_length=2,primary_key=True)
    MAV_rlydesc = models.CharField(max_length=100,null=True)
    MAV_rlyhq = models.CharField(max_length=50,null=True)
    MAV_pingbookno = models.IntegerField(null= True)
    MAV_railprounit = models.CharField(max_length=1,null=True)
    MAV_shrtraildesc = models.CharField(max_length=4,null= True)
    MAS_rlyorder = models.SmallIntegerField(null=True)
    MAV_rlyhq1 = models.CharField(max_length=100,null=True)
    MAV_hirlydesc = models.CharField(max_length=200,null=True)
    MAV_hirlyhq = models.CharField(max_length=100,null=True)
    
class custom_menu(models.Model):
    m_id=models.IntegerField(null=True)
    menu=models.CharField(max_length=50,null=True)
    url=models.CharField(max_length=100,null=True)
    perent_id=models.IntegerField(null=True)
    role=models.CharField(max_length=200,null=True)
    icons=models.CharField(max_length=100,null=True)
 
class railwayLocationMaster(models.Model):
    rly_unit_code = models.AutoField(primary_key=True)
    location_code = models.CharField(max_length=10,null=True)
    location_type = models.CharField(max_length=5,null=True)
    location_description = models.CharField(max_length=100)
    parent_location_code = models.CharField(max_length=10) 
    parent_id = models.IntegerField(max_length=50,null=True) 
    last_update = models.DateTimeField(auto_now=True)
    modified_by = models.CharField(max_length=30,null=True)
    station_code= models.CharField(max_length=5,null=True)
    rstype= models.CharField(max_length=15,null=True)
    location_type_desc= models.CharField(max_length=20,null=True)
    delete_flag=models.BooleanField(default=False)
    deleted_flag=models.BooleanField(default=False)
    parent_rly_unit_code=models.CharField(max_length=10,null=True)

class MED_userrlsn(models.Model):
    MAV_usergrpcode = models.CharField(max_length=1,null=True)
    MAV_userlvcode = models.CharField(max_length=2,null=True)
    MAV_usercode = models.CharField(max_length=3,null=True)
    MAV_rusrgrpcode = models.CharField(max_length=1,null=True)
    MAV_rusrlvlcode = models.CharField(max_length=2,null=True)
    MAV_rusrcode = models.CharField(max_length=3,null=True)

 #for states name
class MED_stat(models.Model):
    name = models.CharField(max_length=50)

class station_master(models.Model):
    stnshortcode=models.CharField(primary_key=True,editable=False,unique=True,max_length=6)
    division_code = models.CharField(max_length=10,null=True)
    railway_code = models.CharField(max_length=10,null=True)    
    rly_id_id=models.ForeignKey('railwaylocationmaster',related_name= 'railwaylocation_master_railways_station_master',on_delete=models.CASCADE,null=True)
    div_id_id=models.ForeignKey('railwaylocationmaster',related_name= 'railwaylocation_master_division_station_master',on_delete=models.CASCADE,null=True)
    station_cat = models.CharField(max_length=2,null=True)
    station_cat_id = models.CharField(max_length=50,editable=False,null=True)
    lastmodified_by= models.CharField( max_length=20, blank=True, null=True)
    created_by=models.CharField( max_length=20, blank=True, null=True)
    station_name=models.CharField(max_length=50,null=True)
    created_on=models.DateTimeField(null=True, blank=True)
    lastmodified_on=models.DateTimeField(null=True, blank=True)
    delete_flag=models.BooleanField(default=False)


   
class MED_userprsninfo(models.Model):
    MAV_ID=models.AutoField(primary_key=True)
    MAV_userid =models.IntegerField(null=True)
    MAV_resaddr1 =models.CharField(max_length=50,null=True)
    MAV_resaddr2 =models.CharField(max_length=50,null=True)
    MAV_resaddr3=models.CharField(max_length=50,null=True)
    MAV_resaddr4 =models.CharField(max_length=50,null=True)
    MAV_offaddr1 =models.CharField(max_length=50,null=True)
    MAV_offaddr2 =models.CharField(max_length=50,null=True)
    MAV_offaddr3 =models.CharField(max_length=50,null=True)
    MAV_offaddr4 =models.CharField(max_length=50,null=True)
    MAV_wrkphno1 =models.CharField(max_length=15,null=True)
    MAV_wrkphno2=models.CharField(max_length=15,null=True)
    MAV_wrkphno3 =models.CharField(max_length=15,null=True)
    MAV_offpaph =models.CharField(max_length=15,null=True)
    MAV_mobno =models.CharField(max_length=15,null=True)
    MAV_mail =models.CharField(max_length=50,null=True)
    MAV_faxno =models.CharField(max_length=15,null=True)
    MAD_datetimng =models.DateTimeField(null=True)
    MAV_respin =models.CharField(max_length=6,null=True)
    MAV_offpin =models.CharField(max_length=6,null=True)

class MEM_PRSLTHRWFRWDEVNT(models.Model):
    MAVEVNTCODE=models.CharField(max_length=2,null=True)
    MAVEVNTDESC=models.CharField(max_length=50,null=True)

class MEM_PRSLPRGS(models.Model):
    MAVTYPE=models.CharField(max_length=2,null= True)
    MAVDESC=models.CharField(max_length=20, null=True)

class MED_PRSLTHRWFRWD(models.Model):
    MAVFINYEAR=models.CharField(max_length=18,null=True)
    MAVRAILCODE=models.CharField(max_length=18,null=True)
    MAVPRSLNUM=models.CharField(primary_key=True,max_length=18,default='')
    MATEDITRVSDATE=models.DateTimeField(null=True)
    MAVDESC=models.CharField(max_length=200,null=True)
    MAVCNSE=models.CharField(max_length=50,null=True)
    MAVQTY=models.CharField(max_length=3,null=True)
    MAVPRCHFROM=models.CharField(max_length=200,null=True)
    MAVALCNCODE=models.ForeignKey('MED_ALCNN', on_delete=models.CASCADE, blank=True, null=True)
    MAVSCNDCOST=models.CharField(max_length=35,null=True)
    MAVABOV=models.CharField(max_length=10,null=True)
    MAVLTSTATPDCOST=models.CharField(max_length=38,null=True)
    MAVBLNCTOCOMPWORK=models.CharField(max_length=15,null=True)
    MAVEVNTCODE=models.CharField(max_length=40,null=True)
    MAVRMRK=models.CharField(max_length=1000,null=True)
    MAVGMPOW=models.CharField(max_length=1,null=True)
    MAVUSERID=models.CharField(max_length=86,null=True)
    MAVSTTS=models.CharField(max_length=40,null=True)
    MAVCURRSTTS=models.CharField(max_length=39,null=True)
    MAVTOTLEXPDINCR=models.CharField(max_length=20,null=True)
    MAVALCN=models.CharField(max_length=20,null=True)
    MABDELTFLAG=models.BooleanField(default=False)

class MEM_ITEMMSTN(models.Model):
    MAV_ITEM_CODE = models.CharField(max_length =3,primary_key=True)
    MAV_ITEM_NAME = models.CharField(max_length=50, null = True)
    MAV_CFMW =  models.CharField(max_length=1, null = True)
    MAV_HIITEMNAME =  models.CharField(max_length=100, null = True)
    MAV_HIMITEMNAME =  models.CharField(max_length= 100, null = True)

# class MED_ASSTRGNN(models.Model):
#     ASST_ID = models.AutoField(primary_key=True)
#     MAVASSTCODE = models.CharField(max_length=10)
#     MAV_ITEMNAME = models.CharField(max_length=50, null = True)
#     MAVPRSLNO = models.CharField(max_length=13, null = True)
#     # MAVASSTCODE = models.CharField(max_length=10,primary_key=True)
#     MAVITEMCODE = models.CharField(max_length=25, null = True)
#     MAVDESC =  models.CharField(max_length= 100, null = True)
#     MAIYEARPURC =  models.IntegerField(max_length=5, null = True)
#     MAIYEARINS =  models.IntegerField(max_length= 5, null = True)
#     MAICOST = models.IntegerField(max_length=12,null=True)
#     MAILIFE = models.IntegerField(max_length=10,null=True)
#     MAVRAILCODE =  models.CharField(max_length= 2, null = True)
#     MAVDEPTCODE =  models.ForeignKey('MEM_DEPTMSTN',on_delete=models.CASCADE, null=True)
#     MAVDVSNCODE =  models.CharField(max_length= 5, null = True)
#     MACINUSE =  models.CharField(max_length= 1, null = True)
#     MAVCAT =  models.CharField(max_length= 3, null = True)
#     MAVRLCT =  models.CharField(max_length= 1, null = True)
#     MAVUSERID =  models.CharField(max_length= 15, null = True)
#     MAIEXPLIFE =  models.IntegerField(max_length= 3, null = True)
#     MAVHIDESC =  models.CharField(max_length= 100, null = True)
#     MAVLANG =  models.CharField(max_length= 1, null = True)
#     MADDATETIME =  models.DateField(max_length= 25, null = True)
#     STATUS =  models.CharField(max_length= 50, null = True) 
#     delete_flag = models.BooleanField(default=False)
#     CNDT_flag=models.IntegerField(max_length=2,null=False,default=0) #0-Cond, 1-Wk, 2-NWK, 3-RRQ, 4-UCOM
#     RPLC_flag=models.IntegerField(max_length=2,null=False,default=0) #0-ASK REPL ,1-NOT ASK PEPL


class MED_ASSTRGNN(models.Model):
    ASST_ID = models.AutoField(primary_key=True)
    MAVASSTCODE = models.CharField(max_length=10)
    MAV_ITEMNAME = models.CharField(max_length=50, null = True)
    MAVPRSLNO = models.CharField(max_length=13, null = True)
    # MAVASSTCODE = models.CharField(max_length=10,primary_key=True)
    MAVITEMCODE = models.CharField(max_length=25, null = True)
    MAVDESC =  models.CharField(max_length= 100, null = True)
    MAIYEARPURC =  models.IntegerField(max_length=5, null = True)
    MAIYEARINS =  models.IntegerField(max_length= 5, null = True)
    MAICOST = models.IntegerField(max_length=12,null=True)
    MAILIFE = models.IntegerField(max_length=10,null=True)
    MAVRAILCODE =  models.CharField(max_length= 2, null = True)
    MAVDEPTCODE =  models.ForeignKey('MEM_DEPTMSTN',on_delete=models.CASCADE, null=True)
    MAVDVSNCODE =  models.CharField(max_length= 5, null = True)
    MACINUSE =  models.CharField(max_length= 1, null = True)
    MAVCAT =  models.CharField(max_length= 3, null = True)
    MAVRLCT =  models.CharField(max_length= 1, null = True)
    MAVUSERID =  models.CharField(max_length= 15, null = True)
    MAIEXPLIFE =  models.IntegerField(max_length= 3, null = True)
    MAVHIDESC =  models.CharField(max_length= 100, null = True)
    MAVLANG =  models.CharField(max_length= 1, null = True)
    MADDATETIME =  models.DateField(max_length= 25, null = True)
    STATUS =  models.CharField(max_length= 50, null = True) 
    delete_flag = models.BooleanField(default=False)
    CNDT_flag=models.IntegerField(max_length=2,null=False,default=0) #0-Cond, 1-Wk, 2-NWK, 3-RRQ, 4-UCOM
    RPLC_flag=models.IntegerField(max_length=2,null=False,default=0) #0-ASK REPL ,1-NOT ASK PEPL
    MAV_COFCODE= models.CharField(max_length=50, null=True)

class MED_ASSTRGNN_DRAFT(models.Model):
    ASST_ID = models.AutoField(primary_key=True)
    MAVASSTCODE = models.CharField(max_length=10)
    MAV_ITEMNAME = models.CharField(max_length=50, null = True)
    MAVPRSLNO = models.CharField(max_length=13, null = True)
    # MAVASSTCODE = models.CharField(max_length=10,primary_key=True)
    MAVITEMCODE = models.CharField(max_length=25, null = True)
    MAVDESC =  models.CharField(max_length= 100, null = True)
    MAIYEARPURC =  models.IntegerField(max_length=5, null = True)
    MAIYEARINS =  models.IntegerField(max_length= 5, null = True)
    MAICOST = models.IntegerField(max_length=12,null=True)
    MAILIFE = models.IntegerField(max_length=10,null=True)
    MAVRAILCODE =  models.CharField(max_length= 2, null = True)
    MAVDEPTCODE =  models.ForeignKey('MEM_DEPTMSTN',on_delete=models.CASCADE, null=True)
    MAVDVSNCODE =  models.CharField(max_length= 5, null = True)
    MACINUSE =  models.CharField(max_length= 1, null = True)
    MAVCAT =  models.CharField(max_length= 30, null = True)
    MAVRLCT =  models.CharField(max_length= 1, null = True)
    MAVUSERID =  models.CharField(max_length= 15, null = True)
    MAIEXPLIFE =  models.IntegerField(max_length= 3, null = True)
    MAVHIDESC =  models.CharField(max_length= 100, null = True)
    MAVLANG =  models.CharField(max_length= 1, null = True)
    MADDATETIME =  models.DateField(max_length= 25, null = True)
    STATUS =  models.CharField(max_length= 50, null = True) 
    delete_flag = models.BooleanField(default=False)
    CNDT_flag=models.IntegerField(max_length=2,null=False,default=0) #0-Cond, 1-Wk, 2-NWK, 3-RRQ, 4-UCOM
    RPLC_flag=models.IntegerField(max_length=2,null=False,default=0) #0-ASK REPL ,1-NOT ASK PEPL



class MEM_PRSLN(models.Model):
    ID = models.AutoField(primary_key=True)
    MAIFINYEAR =  models.CharField(max_length=7, null = True)
    MAVPRSLNO = models.CharField(max_length=13,null=True)
    MAVDRFTPRSLNO = models.CharField(max_length=10 , null = True)
    MANVRSNNO=  models.DecimalField(max_digits= 2,decimal_places=0, null = True)
    MAVRLYCODE = models.ForeignKey('MED_rlymstr',on_delete=models.CASCADE,blank=True,null=True)
    MAVDIVCODE= models.CharField(max_length =5, null= True) 
    MAVITEMCODE = models.CharField(max_length=50,null = True) 
    MAVCATCODE = models.CharField(max_length= 1,null = True)
    MAVALCNCODE = models.ForeignKey('MED_ALCNN', on_delete=models.CASCADE,max_length= 2,null= True)
    MAVCFMW = models.CharField(max_length=1,null= True) 
    MANQTY = models.DecimalField(max_digits=4, decimal_places=0,null=True)
    MANCOST = models.DecimalField(max_digits=15,decimal_places=2,null= True)
    MAVADDNRPLC = models. CharField (max_length=1,null= True)
    MAVPRCHFROM = models.CharField(max_length=35, null= True) 
    MANTTLCOST = models. DecimalField(max_digits=15 ,decimal_places = 2,null= True)
    MAVVTED = models.CharField(max_length=2, null=True) 
    MAVUSERID = models.CharField(max_length=15, null = True) 
    MAVVTED1  = models.CharField(max_length=1, null= True)
    MAVVTED2  = models.CharField(max_length=1,null= True)
    MADVRSNDATETIME = models.DateTimeField(null = True)
    MAVCNSN = models.CharField(max_length=50, null = True)  
    MAVDISPCODE = models.CharField(max_length=1, null= True)
    MAVPROSTTS = models.CharField(max_length= 1,null= True) 
    MAVCRTRC = models.CharField(max_length=15,null=True)
    MAVDESC = models.CharField(max_length=150,null= True) 
    MAVSHRTDESC = models.CharField(max_length=50, null=True) 
    MANBASCCOST = models.DecimalField(max_digits=15, decimal_places=2, null=True) 
    MAVRVSINST = models.CharField(max_length=15,null= True)
    MAVUSERCODE = models.CharField(max_length=4, null = True)
    MAVLOCN = models.CharField(max_length=50, null = True)
    MAVINDG = models.CharField(max_length=20, null=True) 
    MAVDEPTCODE  = models.ForeignKey('MEM_DEPTMSTN',on_delete=models.CASCADE, null=True)
    MAVREVS = models.CharField(max_length=1, null = True)
    MAVGMSANC = models.CharField(max_length=1,null= True) 
    MAVACTV = models.CharField(max_length=1,null=True)  
    MAVPRSLTYPE = models.CharField(max_length=1,null= True)
    MAVMRKDSBMT  = models.CharField(max_length=1,null= True)
    MASPRGMNO  = models.SmallIntegerField(max_length=1,null = True)
    MAVHIDESC = models.CharField(max_length=100,null= True) 
    MAVHISRTDESC  = models.CharField(max_length=100, null = True)
    MAVHICNSN = models.CharField(max_length=60 , null= True)
    MAVHILOCN = models.CharField(max_length=100,null= True)
    MADEDITRVSDATETIME= models.DateTimeField(max_length=3, null = True) 
    MAVLANG  = models.CharField(max_length=1, null = True)
    MAVHIINDG = models.CharField(max_length=40, null = True)
    MAVHIPRCHFROM = models.CharField(max_length=70, null = True) 
    MAVPLANHEAD = models.CharField(max_length=4, null = True)
    delete_flag=models.BooleanField(default=False)
    status_flag1=models.IntegerField(max_length=2,null=False,default=0)   #Draft=0,Uv_divi,rej_df=1,vet_HQ,HQF_approve=2,vet_Divi,approved_divi=10,HQF_Pending_finance,forwarded_divi=6,forwarded_divi=11,rej=3,Comp_user=4,Comp_finance=5,submitted_finance=9
    status_flag = models.IntegerField(default=0)

    class Meta:
        constraints = [
            CheckConstraint(
                check=Q(status_flag__gte=0, status_flag__lte=2),
                name='status_flag_const',
            )
        ]

class MEM_PRSLN_DRAFT(models.Model):
    ID = models.AutoField(primary_key=True)
    MAIFINYEAR =  models.CharField(max_length=7, null = True)
    MAVPRSLNO = models.CharField(max_length=13,null=True)
    MAVDRFTPRSLNO = models.CharField(max_length=10 , null = True)
    MANVRSNNO=  models.DecimalField(max_digits= 2,decimal_places=0, null = True)
    MAVRLYCODE = models.ForeignKey('MED_rlymstr',on_delete=models.CASCADE,blank=True,null=True)
    MAVDIVCODE= models.CharField(max_length =5, null= True) 
    MAVITEMCODE = models.CharField(max_length=50,null = True) 
    MAVCATCODE = models.CharField(max_length= 1,null = True)
    MAVALCNCODE = models.ForeignKey('MED_ALCNN', on_delete=models.CASCADE,max_length= 2,null= True)
    MAVCFMW = models.CharField(max_length=1,null= True) 
    MANQTY = models.DecimalField(max_digits=4, decimal_places=0,null=True)
    MANCOST = models.DecimalField(max_digits=15,decimal_places=2,null= True)
    MAVADDNRPLC = models. CharField (max_length=1,null= True)
    MAVPRCHFROM = models.CharField(max_length=35, null= True) 
    MANTTLCOST = models. DecimalField(max_digits=15 ,decimal_places = 2,null= True)
    MAVVTED = models.CharField(max_length=2, null=True) 
    MAVUSERID = models.CharField(max_length=15, null = True) 
    MAVVTED1  = models.CharField(max_length=1, null= True)
    MAVVTED2  = models.CharField(max_length=1,null= True)
    MADVRSNDATETIME = models.DateTimeField(null = True)
    MAVCNSN = models.CharField(max_length=50, null = True)  
    MAVDISPCODE = models.CharField(max_length=1, null= True)
    MAVPROSTTS = models.CharField(max_length= 1,null= True) 
    MAVCRTRC = models.CharField(max_length=15,null=True)
    MAVDESC = models.CharField(max_length=150,null= True) 
    MAVSHRTDESC = models.CharField(max_length=50, null=True) 
    MANBASCCOST = models.DecimalField(max_digits=15, decimal_places=2, null=True) 
    MAVRVSINST = models.CharField(max_length=15,null= True)
    MAVUSERCODE = models.CharField(max_length=4, null = True)
    MAVLOCN = models.CharField(max_length=50, null = True)
    MAVINDG = models.CharField(max_length=20, null=True) 
    MAVDEPTCODE  = models.ForeignKey('MEM_DEPTMSTN',on_delete=models.CASCADE, null=True)
    MAVREVS = models.CharField(max_length=1, null = True)
    MAVGMSANC = models.CharField(max_length=1,null= True) 
    MAVACTV = models.CharField(max_length=1,null=True)  
    MAVPRSLTYPE = models.CharField(max_length=1,null= True)
    MAVMRKDSBMT  = models.CharField(max_length=1,null= True)
    MASPRGMNO  = models.SmallIntegerField(max_length=1,null = True)
    MAVHIDESC = models.CharField(max_length=100,null= True) 
    MAVHISRTDESC  = models.CharField(max_length=100, null = True)
    MAVHICNSN = models.CharField(max_length=60 , null= True)
    MAVHILOCN = models.CharField(max_length=100,null= True)
    MADEDITRVSDATETIME= models.DateTimeField(max_length=3, null = True) 
    MAVLANG  = models.CharField(max_length=1, null = True)
    MAVHIINDG = models.CharField(max_length=40, null = True)
    MAVHIPRCHFROM = models.CharField(max_length=70, null = True) 
    MAVPLANHEAD = models.CharField(max_length=4, null = True)
    delete_flag=models.BooleanField(default=False)
    status_flag1 = models.IntegerField(default=0)

class MED_PRSLRPLCDTLS(models.Model):
    MAVFINYEAR = models.IntegerField(max_length =5,null=True)
    MAVPRSLNO = models.CharField(max_length=13, null = True)
    MANSIFTNO = models.IntegerField(max_length=25, null = True)
    MAVJOBLOAD =  models.CharField(max_length= 100, null = True)
    MAVWORKLOAD =  models.CharField(max_length=5, null = True)
    MAVTOTLSMLRMACN =  models.CharField(max_length= 5, null = True)
    MAVCAPSHRTFALL = models.CharField(max_length=12,null=True)
    MAVBREKDWNFRQN = models.CharField(max_length=10,null=True)
    MAVBREKDWNVLUE =  models.CharField(max_length= 2, null = True)
    MAVACCRRQRM =  models.CharField(max_length= 3, null = True)
    MAACTLCAPB =  models.CharField(max_length= 5, null = True)

class MED_PRSLRMRKN(models.Model):
    MAVFINYEAR = models.IntegerField(null=True)
    MAVPRSLNO = models.CharField(max_length=13, null = True)
    MANVRSNNO = models.IntegerField( null = True)
    MAVRMRK =  models.CharField(max_length= 150 , null = True)
    MAVUSERID =  models.CharField(max_length=15, null = True)
    MADRMRKDATETIME =  models.DateTimeField(null = True)
    MASRMRKCODE = models.IntegerField(null=True)
    MATHIRMRK = models.CharField(max_length=100,null=True)

class MED_PRSLUPLDFILE(models.Model):
    MAIFINYEAR = models.IntegerField(null=True)
    MAVPRSLNO = models.CharField(max_length=13, null = True)
    MANVRSNNO = models.CharField( max_length= 2,null = True)
    MANRLYCODE =  models.IntegerField(max_length= 2 , null = True)
    MAISNO =  models.IntegerField(null = True)
    MAVPDFNAME =  models.CharField(max_length=100,null=True)
    MAVORGPDFNAME = models.CharField(max_length=100,null=True)
    MAVPDFTITL = models.CharField(max_length=100,null=True)
    MAVACTV = models.CharField(max_length=1,null=True)
    MADUPLDDATETIME = models.DateTimeField(null=True)
    MASPDFCODE = models.SmallIntegerField(null=True)
    MAVUSERID = models.CharField(max_length=15,null=True)
    DLTFLAG = models.BooleanField(default=False)

class MEM_ITEMDTLN(models.Model):
    MAV_ITEMDETWDE = models.CharField(max_length=50,null=True)
    MAV_ITEMDESC = models.CharField(max_length=255, null = True)
    MAV_OFCR = models.CharField( max_length=255,null = True)
    MAV_NEWFLD =  models.CharField(max_length=255, null = True)
    MAV_SPFNNO =  models.CharField(max_length=255,null = True)
    MAV_SPFNNO1314 =  models.CharField(max_length=255,null=True)
    MAV_SPFNNO1516 = models.CharField(max_length=255,null=True)
    MAV_SPFNNO1617 = models.CharField(max_length=255,null=True)
    MAV_SPCNODTL = models.CharField(max_length=50,null=True)
    MAV_SPECYEAR = models.CharField(max_length=25,null=True)
    MAV_DOCADDR = models.CharField(max_length=100,null=True)
    MAV_MDESC1 = models.CharField(max_length=100,null=True)
    MAV_MDESC2 = models.CharField(max_length=100,null=True)
    MAV_CPCT1 = models.CharField(max_length=100,null=True)
    MAV_CPCT2 = models.CharField(max_length=100, null = True)
    MAD_COST1112 = models.DecimalField( max_digits= 18,decimal_places=2,null = True)
    MAD_COST1213 =  models.DecimalField( max_digits= 18,decimal_places=2, null = True)
    MAD_COST1314 =  models.DecimalField(max_digits= 18,decimal_places=2,null = True)
    MAD_ISUPDT =  models.DecimalField(max_digits= 1,decimal_places=0,null = True)
    MAV_UPDT = models.CharField(max_length=50,null = True)
    MAD_STTS = models.DecimalField(max_digits= 1,decimal_places=0,null = True)
    MAV_ADDR3 = models.CharField(max_length=500,null = True)
    MAD_ADDR4 = models.DecimalField( max_digits= 18,decimal_places=2, null = True)
    MAD_ADDR5 = models.CharField(max_length=500,null = True)
    MAD_ADDR6 = models.DecimalField( max_digits= 18,decimal_places=2, null = True)
    MAV_ADDR7 = models.CharField(max_length=500,null = True)
    MAD_ADDR8 = models.DecimalField( max_digits= 18,decimal_places=2, null = True)
    MAV_SPFNNO1415 = models.CharField(max_length=500,null = True)
    MAD_COST1415 =  models.DecimalField( max_digits= 18,decimal_places=2, null = True)
    MAD_COST1516 =  models.DecimalField( max_digits= 18,decimal_places=2, null = True)
    MAD_COST1617 =  models.DecimalField( max_digits= 18,decimal_places=2, null = True)
    MAV_SPFNNO1718 = models.CharField(max_length=500,null = True)
    MAD_COST1718 = models.DecimalField(max_digits= 18,decimal_places=2, null = True)
    MAV_SPFNNO1819 = models.CharField(max_length=500,null = True)
    MAD_COST1819 = models.DecimalField(max_digits= 18,decimal_places=2, null = True)
    MAV_SPFNNO1920 = models.CharField(max_length=500,null = True)
    MAD_COST1920 = models.DecimalField(max_digits= 18,decimal_places=2, null = True)
    MAD_ISSELECTED = models.DecimalField(max_digits= 1,decimal_places=0, null = True)
    MAV_SPFNNO2021 = models.CharField(max_length=500,null = True)
    MAD_COST2021 = models.DecimalField(max_digits= 18,decimal_places=0, null = True)
    MAV_SPFNNO2122 = models.CharField(max_length=500,null = True)
    MAD_COST2122 =  models.DecimalField(max_digits= 18,decimal_places=0, null = True)
    MAV_SPFNNO2223 =  models.CharField(max_length=500,null=True)
    MAD_COST2223 =  models.DecimalField(max_digits= 18,decimal_places=0, null = True)
    MAV_SPFNNO2324 = models.CharField(max_length=500,null=True)
    MAD_COST2324 = models.DecimalField(max_digits= 18,decimal_places=0, null = True)
    MAV_SPFNNO2425 = models.CharField(max_length=500,null = True)
    MAD_COST2425 = models.DecimalField(max_digits= 18,decimal_places=0, null = True)

class MED_MNTYPRGS(models.Model):
    MAVFINYEAR = models.CharField(max_length=4,null=True)
    MAVMON = models.CharField(max_length=5,null=True)
    MAVRLYCODE =models.ForeignKey('MED_rlymstr',on_delete=models.CASCADE)
    MAIMACCFMW = models.IntegerField(max_length=10,null=True)
    MAIMACCFMWEXPD= models.IntegerField(max_length=10,null=True)
    MAISUPPCFMW = models.IntegerField(max_length=10,null= True)
    MAIMACSUPPCOFEXPD = models.IntegerField(max_length=10,null=True)
    MAIMACCOS= models.IntegerField(max_length=10,null= True)
    MAIMACCOSEXPD= models.IntegerField(max_length=10,null=True)
    MAIMACSUPPCOS= models.IntegerField(max_length=10,null=True)
    MAIMACSUPPCOSEXPD= models.IntegerField(max_length=10,null=True)
    MABDELTFLAG=models.BooleanField(default=False)

class MEM_PRCHORDR(models.Model):
    MAV_RLY = models.CharField(max_length=2)
    MAV_PRCHKEY = models.CharField(max_length=10,blank=True,null=True)
    MAV_PRCHORDRNUM = models.CharField(max_length=15,blank=True,null=True)
    MAT_PRCHORDRDATE = models.DateTimeField()
    MAV_PRCHCTGY = models.CharField(max_length=10,blank=True,null=True)
    MAV_VCODE = models.CharField(max_length=8,blank=True,null=True)
    MAV_FIRM = models.CharField(max_length=150,blank=True,null=True)
    MAF_RATE = models.FloatField(blank=True,null=True)
    MAV_CRNC = models.CharField(max_length=4,blank=True,null=True)
    MAV_CNSE = models.CharField(max_length=8,blank=True,null=True)
    MAV_CNSENAME = models.CharField(max_length=550,blank=True,null=True)
    MAF_VLUE = models.FloatField(blank=True,null=True)
    MAF_PRCHORDRQTY = models.FloatField(blank=True,null=True)
    MAV_PLNUM = models.CharField(max_length=15,blank=True,null=True)
    MAV_DESC = models.CharField(max_length=4000,blank=True,null=True)
    MAV_UNIT = models.CharField(max_length=15,blank=True,null=True)
    MAT_ORGINALDLVRPERD = models.DateTimeField(blank=True,null=True)
    MAF_QTYRCPTNOTE = models.FloatField(blank=True,null=True)
    MAF_BLNCQTY = models.FloatField(blank=True,null=True)
    MAV_PRCHORDRSR = models.CharField(max_length=3,blank=True,null=True)
    MAF_QTYCANCELLED = models.FloatField(blank=True,null=True)
    MAF_QTYSUPPLIED = models.FloatField(blank=True,null=True)
    MAV_STTS = models.CharField(max_length=2,blank=True,null=True)
    MAF_ITEMVLUE = models.FloatField(blank=True,null=True)
    MAF_EXTENSIONPERD = models.CharField(max_length=25,blank=True,null=True)
    MAV_INSPAGNC=  models.CharField(max_length=100,blank=True,null=True)
    class Meta:
        unique_together =['MAV_RLY','MAV_PRCHORDRNUM','MAT_PRCHORDRDATE','MAV_PRCHORDRSR']







class MED_PRSLCOST_DRAFT(models.Model):
    MAVFINYEAR = models.CharField(max_length =7,null=True)
    MANPRSNNO = models.CharField(max_length =13,null=True)
    MANVRSNNO = models.IntegerField(max_length =2,null=True)
    MANCPCODE = models.IntegerField(max_length=3, null=True)
    MANCPAMNT = models.FloatField(max_length=(12,2),null=True)
    MANCPPER = models.FloatField( max_length=(10,2), null=True)

class MED_PRSLJSTN_DRAFT(models.Model):
    MAVPRSLNO = models.CharField(max_length=13, null = True)
    MATJSFN= models.TextField(max_length=150,null=True)
    MATHIJSFN= models.TextField(max_length=150,null=True)
    DLTFLAG = models.BooleanField(default=False)



class MED_PRSLRPLCDTLS_DRAFT(models.Model):
    MAVFINYEAR = models.IntegerField(max_length =5,null=True)
    MAVPRSLNO = models.CharField(max_length=13, null = True)
    MANSIFTNO = models.IntegerField(max_length=25, null = True)
    MAVJOBLOAD =  models.CharField(max_length= 100, null = True)
    MAVWORKLOAD =  models.CharField(max_length=5, null = True)
    MAVTOTLSMLRMACN =  models.CharField(max_length= 5, null = True)
    MAVCAPSHRTFALL = models.CharField(max_length=12,null=True)
    MAVBREKDWNFRQN = models.CharField(max_length=10,null=True)
    MAVBREKDWNVLUE =  models.CharField(max_length= 2, null = True)
    MAVACCRRQRM =  models.CharField(max_length= 3, null = True)
    MAACTLCAPB =  models.CharField(max_length= 5, null = True)


class MED_PRSLUPLDFILE_DRAFT(models.Model):
    MAIFINYEAR = models.IntegerField(null=True)
    MAVPRSLNO = models.CharField(max_length=13, null = True)
    MANVRSNNO = models.CharField( max_length= 2,null = True)
    MANRLYCODE =  models.IntegerField(max_length= 2 , null = True)
    MAISNO =  models.IntegerField(null = True)
    MAVPDFNAME =  models.CharField(max_length=100,null=True)
    MAVORGPDFNAME = models.CharField(max_length=100,null=True)
    MAVPDFTITL = models.CharField(max_length=100,null=True)
    MAVACTV = models.CharField(max_length=1,null=True)
    MADUPLDDATETIME = models.DateTimeField(null=True)
    MASPDFCODE = models.SmallIntegerField(null=True)
    MAVUSERID = models.CharField(max_length=15,null=True)
    DLTFLAG = models.BooleanField(default=False)

class med_prop_trans(models.Model):
    tid=models.AutoField(primary_key=True)
    MAVPRSLN=models.ForeignKey(MEM_PRSLN,on_delete=models.CASCADE)
    tdate=models.DateTimeField()
    fro=models.CharField(blank=True,null=True,max_length=120)
    to=models.CharField(blank=True,null=True,max_length=120)
    action=models.CharField(blank=True,null=True,max_length=20)
    remarks=models.CharField(blank=True,null=True,max_length=1000)
    stateflag=models.CharField(blank=True,null=True,default='0',max_length=1)

class MED_PRSLVTED(models.Model):
    MAIFINYEAR = models.IntegerField(null=True)
    MAVPRSLNO = models.CharField(max_length=13, null = True)
    MANVRSNNO=  models.DecimalField(max_digits= 2,decimal_places=0, null = True)
    MADSMTDDATE= models.DateTimeField(null = True) 
    MAVRPLY=models.CharField(null=True,max_length=2500)
    MAVSMTDBY=models.CharField(null=True,max_length=50)
    MAISMTDLVLCODE= models.IntegerField(max_length=3, null = True)
    MADVTEDDATE=models.DateTimeField(null = True) 
    MAVVTEDSTTS=models.CharField(null=True,max_length=2)
    MAVVTEDRMRK=models.CharField(null=True,max_length=2500)
    MAVVTEDBY=models.CharField(null=True,max_length=50)
    MAVUSERLVLCODE=models.ForeignKey( 'MED_userlvls', on_delete=models.CASCADE, null=True)
    MAVOTHRRMRK=models.CharField(null=True,max_length=2500)
    MAVHIVTEDRMRK=models.CharField(null=True,max_length=5200)
    delete_flag=models.BooleanField(default=False)

class MED_PRSLVTED_DRAFT(models.Model):
    MAIFINYEAR = models.IntegerField(null=True)
    MAVPRSLNO = models.CharField(max_length=13, null = True)
    MANVRSNNO=  models.DecimalField(max_digits= 2,decimal_places=0, null = True)
    MADSMTDDATE= models.DateTimeField(null = True) 
    MAVRPLY=models.CharField(null=True,max_length=2500)
    MAVSMTDBY=models.CharField(null=True,max_length=50)
    MAISMTDLVLCODE= models.IntegerField(max_length=3, null = True)
    MADVTEDDATE=models.DateTimeField(null = True) 
    MAVVTEDSTTS=models.CharField(null=True,max_length=2)
    MAVVTEDRMRK=models.CharField(null=True,max_length=2500)
    MAVVTEDBY=models.CharField(null=True,max_length=50)
    MAVUSERLVLCODE=models.ForeignKey( 'MED_userlvls', on_delete=models.CASCADE, null=True)
    MAVOTHRRMRK=models.CharField(null=True,max_length=2500)
    MAVHIVTEDRMRK=models.CharField(null=True,max_length=5200)


class Post_master(models.Model):
    post_id = models.AutoField(primary_key=True)
    department_code=models.ForeignKey('MEM_DEPTMSTN', on_delete=models.CASCADE, null=True)
    post_desc= models.CharField(max_length=100, blank=True, null=True)
    # rly_unit_code=models.ForeignKey('railwayLocationMaster', on_delete=models.CASCADE, null=True)
    delete_flag=models.BooleanField(default=False)
    modified_by = models.CharField( max_length=20, blank=True, null=True)
    modified_on=models.DateTimeField(auto_now=True, null=True)
    created_on=models.DateTimeField(auto_now_add=True,null=True)
    post_code=models.CharField(max_length=25,blank=True,null=True)
    category = models.CharField( max_length=10, blank=True, null=True)
    pc7_levelmin = models.IntegerField(null=True, blank=True)
    pc7_levelmax = models.IntegerField(null=True, blank=True)

class locationMaster(models.Model):
    pincode = models.IntegerField(primary_key=True)
    district = models.CharField(max_length=30)
    state = models.CharField(max_length=20)
    city  = models.CharField(max_length=50, default="NA")

    class Meta:
        db_table = 'locationMaster'

class AdminMaster(models.Model):
    code = models.BigAutoField(primary_key=True)
    address = models.CharField(max_length=100,null=True)
    pincode = models.ForeignKey(locationMaster, on_delete=models.CASCADE,null=True)
    admin = models.CharField(max_length=30)
    admin_mobile = models.BigIntegerField(unique=True)
    admin_phone = models.CharField(max_length=12,null=True)
    admin_email = models.EmailField(unique=True)
    rly = models.ForeignKey(railwayLocationMaster, on_delete=models.CASCADE)
    status = models.CharField(max_length=10)
    created_on=models.DateTimeField(auto_now_add=True,null=True)
    emp_name=models.CharField(max_length=150,null=True)
    designation=models.CharField(max_length=300,null=True)
    user_id=models.CharField(max_length=10,null=True)


    def str(self):
        return self.admin_email

    class Meta:
        db_table = 'AdminMaster'

class Shop_section(models.Model):    
    section_code = models.CharField( max_length =10)
    section_id = models.CharField(primary_key=True,max_length =10)
    section_desc = models.CharField(null = True,max_length =150)
    shop_code = models.CharField(null = True,max_length =50)
    shop_id = models.CharField(null = True,max_length =50)
    flag = models.CharField(null = True,max_length =1)
    rly_unit_code=models.CharField(max_length =3,null=True,blank=True)
    department_code=models.ForeignKey('MEM_DEPTMSTN', on_delete=models.CASCADE, null=True)
    modified_by = models.CharField( max_length=20, blank=True, null=True)
    modified_on=models.DateTimeField(auto_now=True,null=True,blank=True)
    created_on=models.DateTimeField(auto_now_add=True,null=True,blank=True)


class Category(models.Model):
    id = models.AutoField(primary_key=True)
    category = models.CharField( max_length=10, blank=True, null=True)
    user_role = models.CharField(max_length=20, null=True) 
    hierarchy_level = models.IntegerField(null=True)


class Railwayunit(models.Model):
    Unit_description=models.CharField(null = True,max_length =100, blank=True,unique=True)
    Unit_shortcode = models.CharField(max_length=20,null=True)




class MED_userlvls(models.Model):
    MAV_userlvlcode = models.CharField(max_length=2,primary_key=True)
    MAV_userlvlname = models.CharField(max_length=30,null= True)
    rlgroup = models.CharField(max_length=10,null= True)
    nodel_flag = models.BooleanField(max_length=1,null=True, default=False)
    delete_flag = models.BooleanField(max_length=1,null=True, default=False)
    finance_flag = models.BooleanField(max_length=1,null=True, default=False)
    admin_flag = models.BooleanField(max_length=1,null=True, default=False)
    depthead_flag = models.BooleanField(max_length=1,null=True, default=False)
    os_flag = models.BooleanField(max_length=1,null=True, default=False)


class rlyhead(models.Model):
    rllongdesc = models.CharField(max_length=30,null=True)
    rlshortcode= models.CharField(max_length=100,null=True)
    rltype = models.CharField(max_length=5,null=True)
    head_dlevel =  models.CharField(max_length=100,null=True)


class MEM_usersn(AbstractBaseUser):    
    MAV_userid =models.AutoField(primary_key=True)
    MAV_username = models.CharField(max_length=50,null=True)
    MAV_userdesig = models.CharField(max_length=50,null=True)
    MAV_rlycode = models.ForeignKey('railwayLocationMaster', on_delete=models.CASCADE, null=True )
    MAV_divcode = models.ForeignKey('MED_dvsnmstn', on_delete=models.CASCADE, null=True ) # co-ordinator master
    MAV_usergrpcode = models.ForeignKey( 'MED_usergrpn', on_delete=models.CASCADE, null=True) # to be removed
    MAV_userlvlcode = models.ForeignKey( 'MED_userlvls', on_delete=models.CASCADE, null=True)
    MAV_dispcode = models.CharField(max_length=50,null=True)
    MAV_usercode =models.CharField(max_length=3,null=True)
    MAV_crtdby = models.CharField(max_length=15,null=True)
    MAV_deptcode =models.ForeignKey('MEM_DEPTMSTN',on_delete=models.PROTECT)  
    MAV_mainalis = models.CharField(max_length=1,null=True)
    MAD_datetimecrtn = models.DateTimeField(null=True)
    MAV_stts = models.CharField(max_length=1,null=True)
    MAV_fname = models.CharField(max_length=20,null=True)  # to be removed
    Mav_mname = models.CharField(max_length=20,null=True) # to be removed
    Mav_lname = models.CharField(max_length=20,null=True) # to be removed
    MAD_datetimemdfd = models.DateTimeField(null=True)
    MAV_rprtto = models.ForeignKey('self', on_delete=models.CASCADE, null=True, related_name='usersn_MAV_rprtto')
    MAV_finid = models.ForeignKey('self', on_delete=models.CASCADE, null=True, related_name='usersn_MAV_finid')
    designation_id = models.ForeignKey('MED_LVLDESG', on_delete=models.CASCADE, null=True)
    MAV_mail = models.CharField(max_length=50,null=True) 
    MAV_ph = models.CharField(max_length=15,null=True)
    is_active = models.BooleanField(default=False)
    is_admin = models.BooleanField(default=False)
    last_update = models.DateTimeField(auto_now=True)
    objects = managers.MyUserManager()
    hrms = models.CharField(null=True, max_length=10, unique=True)
    coordinator = models.BooleanField(default=False, null=False, max_length=1)
   
    USERNAME_FIELD = 'MAV_username'
    REQUIRED_FIELDS = []
    unique_together =[('MAV_username',)]

    def get_full_name(self):
        '''
        Returns the first_name plus the last_name, with a space in between.
        '''
        full_name = '%s %s' % (self.mav_fname, self.mav_lname)
        return full_name.strip()

    def get_short_name(self):
        '''suno Returns the short name for the user.'''
        return self.mav_fname

class MED_dvsnmstn(models.Model):
    MAV_dvsncode = models.AutoField(primary_key = True) #division head code
    MAV_railcode = models.ForeignKey('railwayLocationMaster', on_delete=models.CASCADE, null=True )
    MAV_railtype =  models.CharField(max_length=3,null= True)
    MAV_dvsnname = models.CharField(max_length=100,null= True) 
    MAV_dvsnhead = models.CharField(max_length=50,null=True)
    MAV_locname = models.CharField(max_length=50,null=True )
    MAV_stt = models.CharField(max_length=50,null=True)
    MAC_user_id = models.ForeignKey('MEM_usersn', on_delete=models.CASCADE, null=True )  # co-ordinator id
    MAD_datetimecrtn = models.DateTimeField(null=True)
    MAC_flag = models.BooleanField(max_length=1,null=True) # for active True or deactive False
    MAV_hidvsnname = models.CharField(max_length=200,null=True)
    MAV_hilocname = models.CharField(max_length=100,null=True)
    MAV_usergrpcode = models.CharField(max_length=1,null=True)
    MAV_userlvlcode = models.CharField(max_length=2,null=True)

class MEM_usersn_history(models.Model):    
    MAV_hisid =models.AutoField(primary_key=True)
    MAV_username = models.CharField(max_length=50,null=True)
    MAV_userdesig = models.CharField(max_length=50,null=True)
    MAV_rlycode = models.CharField(max_length=50,null=True)
    MAV_divcode = models.CharField(max_length=50,null=True)
    MAV_userlvlcode = models.CharField(max_length=50,null=True)
    MAV_crtdby = models.CharField(max_length=15,null=True)
    MAV_deptcode =models.CharField(max_length=50,null=True) 
    MAD_datetimecrtn = models.DateTimeField(null=True)
    MAV_rprtto = models.CharField(max_length=50,null=True)
    MAV_finid = models.CharField(max_length=50,null=True)
    designation_id = models.CharField(max_length=50,null=True)
    hrms = models.CharField(null=True, max_length=10)
    coordinator = models.BooleanField(default=False, null=False, max_length=1)
    type = models.CharField(null = True, max_length=10)
    remarks = models.CharField(null = True, max_length=300)
    datetimecrtn = models.DateTimeField(null=True)

    prev_username = models.CharField(max_length=50,null=True)
    prev_userdesig = models.CharField(max_length=50,null=True)
    prev_rlycode = models.CharField(max_length=50,null=True)
    prev_divcode = models.CharField(max_length=50,null=True) 
    prev_userlvlcode = models.CharField(max_length=50,null=True)
    prev_crtdby = models.CharField(max_length=15,null=True)
    prev_deptcode = models.CharField(max_length=50,null=True)
    prev_datetimecrtn = models.DateTimeField(null=True)
    prev_rprtto = models.CharField(max_length=50,null=True)
    prev_finid = models.CharField(max_length=50,null=True)
    prev_designation_id = models.CharField(max_length=50,null=True)
    prev_hrms = models.CharField(null=True, max_length=10)
    prev_coordinator = models.BooleanField(default = False, null=True, max_length=1)


class designation_Change_Request(models.Model):
    record_id = models.AutoField(primary_key=True) 
    request_by = models.CharField(max_length=25,null=True) 
    request_date = models.DateTimeField(null=True)
    request_remarks = models.CharField(max_length=100, blank=True, null=True)
    desigination =models.CharField(max_length=100,null=True)  
    
    prev_parent_desig_code = models.CharField(max_length=15,null=True)
    prev_department_code =models.ForeignKey('MEM_DEPTMSTN', on_delete=models.CASCADE, null=True, related_name='designation_Change_Request_prev_department_code')
    prev_rly_unit = models.ForeignKey('railwayLocationMaster', on_delete=models.CASCADE, null=True, related_name='designation_Change_Request_prev_rly_unit')
    prev_contactnumber =models.CharField(max_length=10, blank=True, null=True)
    prev_official_email_ID =models.CharField(max_length=50, blank=True, null=True)
    prev_station_name = models.CharField(max_length=100,null=True)
    prev_maxlevel = models.IntegerField(null=True, blank=True)
    prev_minlevel = models.IntegerField(null=True, blank=True)
    prev_charge = models.CharField(max_length=1,null=True)

    current_parent_desig_code = models.CharField(max_length=15,null=True)
    current_department_code =models.ForeignKey('MEM_DEPTMSTN', on_delete=models.CASCADE, null=True, related_name='designation_Change_Request_curr_department_code')
    current_rly_unit =models.ForeignKey('railwayLocationMaster', on_delete=models.CASCADE, null=True, related_name='designation_Change_Request_curr_rly_unit')
    current_contactnumber =models.CharField(max_length=10, blank=True, null=True)
    current_official_email_ID =models.CharField(max_length=50, blank=True, null=True)
    current_station_name = models.CharField(max_length=100,null=True)
    current_maxlevel = models.IntegerField(null=True, blank=True)
    current_minlevel = models.IntegerField(null=True, blank=True)
    current_charge = models.CharField(max_length=1,null=True)
    
    action_by = models.CharField(max_length=25,null=True) 
    action_date = models.DateTimeField(null=True)
    action_remarks = models.CharField(max_length=100, blank=True, null=True)
    
    status = models.CharField(max_length=12, default='Forwarded') # Forwarded, Acceted, Rejected, Pulled Back
    request_type = models.CharField(max_length=12, null=True,default='Modification') # Modification , New

    forward_to_officer = models.CharField(max_length=10,null=True)
   


#############  added
########### login history and session mgmt table
class login_history(models.Model):
    id = models.BigAutoField(primary_key = True) 
    username = models.CharField(max_length = 100,null = True)
    session_key = models.CharField(max_length = 50, null = True)
    browser_type = models.CharField(max_length = 100,null = True)
    os_type = models.CharField(max_length = 100,null = True)
    ip_address = models.CharField(max_length = 20,null = True)
    login_date_time = models.DateTimeField(auto_now = True)
    logout_date_time = models.DateTimeField(null = True)
    userlvlcode = models.CharField(max_length=2, null = True)

class session_mgmt(models.Model):
    username = models.CharField(primary_key=True,max_length=100)
    session_key = models.CharField(max_length=50, null=True)  

