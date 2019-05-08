Vue.config.productionTip = false;

let app = new Vue({
    delimiters: ['${', '}'],
    el: '#db_switch_app',
    data() {
        return {
            app_data: null,
            this_business: null,
            current_idc: null,
            loading: true,
            errored: false,
            checkedElements: [],
            all_idc: null,
        }
    },
    mounted() {
        jQuery('input[type="checkbox"].flat-red').iCheck({
            checkboxClass: 'icheckbox_flat-green',
            radioClass: 'iradio_flat-green',
            increaseArea: '20%' // optional
        });
        jQuery('input[type="checkbox"].flat-red').on('ifChecked', function (e) {
            // console.log('Checked');
            let data = app.$data.checkedElements;
            let business = $(this).val();
            app.$data.this_business = business;
            data.push(business);
            if (data.length > 1) {
                layui.use('layer', function () {
                    var layer = layui.layer;
                    layer.alert("只能选择一项！", {icon: 2, title: "警告", offset: '100px', closeBtn: 0}, function (index) {
                        jQuery('input[type="checkbox"]').iCheck('uncheck');
                        data = [];
                        layer.close(index);
                    })
                })
            }
            else {
                axios
                    .get(`/db_switch/api/business_info/?search=${business}`)
                    .then(response => {
                        app.$data.app_data = response.data.results[0];
                        app.$data.current_idc = response.data.results[0].current_idc.name;
                        app.$data.all_idc = response.data.results[0].all_idc;
                    })
                    .catch(error => {
                        console.log(error);
                    })
                    .finally(() => {
                        console.log('finish')
                    })
            }
        });
        jQuery('input[type="checkbox"].flat-red').on('ifUnchecked', function (e) {
            // console.log('Unchecked');
            let data = app.$data.checkedElements;
            data.splice(data.indexOf($(this).val()), 1)
        });
    },
    methods: {
        switch_db_idc(idc, e){
            let checked = e.target.checked;
            layui.use('layer', function() {
                var layer = layui.layer;
                var load_index = layer.load(1, {shade: [0.3, '#000'], offset: ['300px', '1000px']});
                axios
                    .get(`/db_switch/switch_master_slave/?business=${app.$data.this_business}&idc=${idc}&checked=${checked}`)
                    .then(response => {
                        // console.log(response);
                        let data = response.data.msg;
                        let data_list = data.split('\n');
                        let processed_data = '';
                        data_list.forEach(e => {
                            if(e.search("失败") != -1 || e.search("Error") != -1 || e.search("异常") != -1){
                                let element = `<p style='color: #ff0000;padding: 10px'>${e.trim()}</p>`;
                                processed_data += element;
                            }
                            else if(e.search("成功") != -1 || e.search("完成") != -1){
                                processed_data += `<p style="color: #008000;padding: 10px;">${e.trim()}</p>`;
                            }
                            else{
                                processed_data += `<p style="padding: 10px;">${e.trim()}</p>`
                            }
                        });
                        if(document.body.offsetWidth > 500){
                            layer.open({
                                type: 1,
                                title: false,
                                area: ['820px', '820px'],
                                content: processed_data
                            })
                        }
                        else{
                            layer.open({
                                type: 1,
                                title: false,
                                area: ['', '800px'],
                                content: processed_data
                            })
                        }
                    })
                    .catch(error => {
                        console.log(error);
                    })
                    .finally(() => {
                        layer.close(load_index)
                    })
            })
        }
    },
    computed: {
        db_idc_state(){
            let ret_dict = {};
            for(var i=0; i<this.all_idc.length; i++){
                if(this.all_idc[i].name === this.current_idc){
                    ret_dict[this.all_idc[i].name] = true;
                }
                else{
                    ret_dict[this.all_idc[i].name] = false;
                }
            }
            return ret_dict
        }
    }
});
