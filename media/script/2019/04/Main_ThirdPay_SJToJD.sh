#!/bin/bash
echo "ThirdPay DB Convert .."
sh /opt/leexs/ms_convert/MS_ConvertThirdPay_SJToJD_main.sh
res_st=`echo $?`
if [[ $res_st == "3" ]];then
	echo "PHP config convert .."
	for i in {75,78,79};do echo 172.28.174.$i;ssh -o ConnectTimeout=5 172.28.174.$i "sed -i 's#192.168.101.137:3306#172.28.174.92:3308#g' /usr/local/nginx/html/THIRDPAY_BG/inc/config.php 2>/dev/null" 2>/dev/null;done
	for i in {90..93};do echo 172.30.100.$i;ssh -o ConnectTimeout=5 172.30.100.$i "sed -i 's#192.168.101.137:3306#172.28.174.92:3308#g' /usr/local/nginx/html/THIRDPAY_BG/inc/config.php 2>/dev/null" 2>/dev/null;done

	echo "MS_ConvertThirdPay_SJToJD convert finished!"
else
        echo "MS_ConvertThirdPay_SJToJD run err!"
fi
	
