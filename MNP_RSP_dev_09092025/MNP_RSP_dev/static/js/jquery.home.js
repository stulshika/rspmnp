
$(document).ready(function(){
    $("#openside").hide();
})
function closeSideBar()
{
   $(".close").css("width","78px"); 
   $(".sidebar.close .nav-links li a .link_name").css("opacity","0");
   $("#closeside").hide();
   $("#openside").show();
}
function openSideBar()
{
   $(".close").css("width","300px"); 
   $(".sidebar.close .nav-links li a .link_name").css("opacity","1");
   $("#openside").hide();
   $("#closeside").show();
}
