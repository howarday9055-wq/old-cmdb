Vue.config.productionTip = false;

let app = new Vue({
    delimiters: ['${', '}'],
    el: '#aliyun_app',
    data(){
        return {
            aliyun_app_data: null,
            processed_data: {
                domain: null,
                idcs: [],
                lines: [],
            },
            checkedElements: [],
            state: true,
        }
    },
    mounted(){
        jQuery('input[type="checkbox"].flat-red').iCheck({
           checkboxClass: 'icheckbox_flat-green',
           radioClass: 'iradio_flat-green',
           increaseArea: '20%' // optional
        });
        jQuery('input[type="checkbox"].flat-red').on('ifChecked', function(e) {
            // console.log('Checked');
            let data = app.$data.checkedElements;
            let domain = $(this).val();
            data.push(domain);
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
                // 获取某个域名的所有A记录
                axios
                    .get(`/dns_switch/api/record_info/?format=json&search=${domain}`)
                    .then(response => {
                        app.$data.aliyun_app_data = response.data.results;
                        let aliyun_app_data = app.$data.aliyun_app_data;
                        let processed_data = app.$data.processed_data;
                        processed_data.domain = domain;
                        for(var i=0; i<aliyun_app_data.length; i++){
                            let idc = aliyun_app_data[i].ip_data.idc.name;
                            let line = aliyun_app_data[i].ip_data.line;
                            let state = aliyun_app_data[i].record_status;
                            if(processed_data.idcs.indexOf(idc) === -1){
                                processed_data.idcs.push(idc)
                            }
                            if(processed_data.lines.indexOf(line) === -1){
                                processed_data.lines.push(line)
                            }
                        }
                    })
                    .catch(error => {
                        console.log(error)
                    })
            }
        });
        jQuery('input[type="checkbox"].flat-red').on('ifUnchecked', function(e){
           // console.log('Unchecked');
           let data = app.$data.checkedElements;
           data.splice(data.indexOf($(this).val()),1)
        });
    },
    updated(){
        layui.use('form', function(){
            var form = layui.form;
            form.render();
        })
    },
    methods: {
        change_state_idc(idc) {
            console.log(idc);
        },
        change_state_line(line) {
            alert(line);
        }
    },
    computed: {
        idc_states(){
            let ret = [];
            for(var i=0; i<this.aliyun_app_data.length; i++) {
                key = this.aliyun_app_data[i].ip_data.idc.name;
                value = this.aliyun_app_data[i].record_status;
                ret.push({name: key, state: value})
            }
            return ret
        },
        line_states(){
            let ret = [];
            for(var i=0; i<this.aliyun_app_data.length; i++) {
                key = this.aliyun_app_data[i].ip_data.line;
                value = this.aliyun_app_data[i].record_status;
                ret.push({name: key, state: value})
            }
            return ret
        }
    }
});