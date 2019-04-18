Vue.config.productionTip = false;

let app = new Vue({
   delimiters: ['${', '}'],
   el: '#my_app',
   data() {
       return {
           return_data: null,
           app_data: null,
           loading: true,
           errored: false,
           checkedElements: [],
           current_data: {
               name: null,
               description: null,
               current_idc: null,
               switch_idc: null,
           },
           processed_data: {
               success: null,
               error: null,
           },
           box_info: false,
           box_danger: false,
       }
   },
   mounted() {
       axios
           .get('/db_switch/api/switchdb/?format=json')
           .then(response => {
               this.app_data = response.data;
           })
           .catch(error => {
               console.log(error);
               this.errored = true
           })
           .finally(() => this.loading = false);
       // this.$nextTick(function() {
       jQuery('input[type="checkbox"].flat-red').iCheck({
           checkboxClass: 'icheckbox_flat-green',
           radioClass: 'iradio_flat-green',
           increaseArea: '20%' // optional
       });
       // });
       jQuery('input[type="checkbox"].flat-red').on('ifChecked', function(e){
           // console.log('Checked');
           let data = app.$data.checkedElements;
           data.push($(this).val());
           if(data.length > 1){
               layui.use('layer', function() {
                   var layer = layui.layer;
                   layer.alert("只能选择一项！", {icon: 2, title: "警告"}, function(index){
                       jQuery('input[type="checkbox"]').iCheck('uncheck');
                       data = [];
                       layer.close(index);
                   })
               })
           }
           let app_data = app.$data.app_data;
           for(var i=0; i<app_data.length; i++){
               if(app_data[i]['name'] === $(this).val()){
                   let current_data = app.$data.current_data;
                   current_data.name = $(this).val();
                   current_data.description = app_data[i]['description'];
                   current_data.current_idc = app_data[i]['current_idc']['name'];
                   if(current_data.current_idc !== app_data[i]['idc1']['name']){
                       current_data.switch_idc = app_data[i]['idc1']['name']
                   }
                   else{
                       current_data.switch_idc = app_data[i]['idc2']['name']
                   }
               }
           }
       });
       jQuery('input[type="checkbox"].flat-red').on('ifUnchecked', function(e){
           // console.log('Unchecked');
           let data = app.$data.checkedElements;
           data.splice(data.indexOf($(this).val()),1)
       });
   },
   methods: {
       switch_idc: function(idc, name) {
           // var switch_url = e.target.getAttribute('data-url');
           var switch_url = this.$refs.data_url.getAttribute('data-url');
           console.log(switch_url);
           layui.use('layer', function() {
               var layer = layui.layer;
               layer.confirm(`确定切换到 ${idc}？`, {
                   icon: 3,
                   title: '',
                   offset: '100px',
                   btn: ['确定', '取消']
               }, function(index) {
                   // layer.msg(`Clicked OK, ${name}`);
                   layer.close(index);
                   // 显示加载动图
                   var load_index = layer.load(1);
                   axios
                       .post(switch_url, {
                           name: name,
                       })
                       .then(response => {
                           app.$data.return_data = response.data;
                           let return_data = app.$data.return_data;
                           if(return_data['rc'] === 0){
                               app.$data.box_info = true
                           }
                           else{
                               app.$data.box_danger = true
                           }
                           if(return_data.hasOwnProperty('success')){
                               app.$data.processed_data.success = return_data['success']
                           }
                           if(return_data.hasOwnProperty('error')){
                               app.$data.processed_data.error = return_data['error']
                           }
                           // console.log(response);
                           layer.open({
                               type: 1,
                               title: false,
                               offset: '50px',
                               area: ['500px', '800px'],
                               content: $('#return_data')
                           })
                       })
                       .catch(error => {
                           console.log(error)
                       })
                       .finally(() => {
                           // console.log('done');
                           layer.close(load_index);
                       })
               }, function(index) {
                   layer.close(index)
               })
           })
       }
   }
});
