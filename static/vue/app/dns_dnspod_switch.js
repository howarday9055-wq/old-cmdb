Vue.config.productionTip = false;

let app = new Vue({
    delimiters: ['${', '}'],
    el: '#dnspod_app',
    data(){
        return {
            dnspod_app_data: null,
            this_domain: null,
            idc_states_raw: null,
            line_states_raw: null,
            checkedElements: [],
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
                        jQuery('input[type="checkbox"].flat-red').iCheck('uncheck');
                        data = [];
                        layer.close(index);
                    })
                })
            }
            else {
                // 获取某个域名的所有A记录
                layui.use('layer', function() {
                    var load_index = layer.load(1, {shade: [0.3, '#000'], offset: ['300px', '1000px']});
                    axios
                        .get(`/dns_switch/dnspod/record_info/?domain=${domain}`)
                        .then(response => {
                            // console.log(response.data);
                            app.$data.dnspod_app_data = response.data;
                            let dnspod_app_data = app.$data.dnspod_app_data;
                            app.$data.idc_states_raw = dnspod_app_data.idc_states;
                            app.$data.line_states_raw = dnspod_app_data.line_states;
                            app.$data.this_domain = domain;
                        })
                        .catch(error => {
                            console.log(error)
                        })
                        .finally(() => {
                            layer.close(load_index);
                        })
                });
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
        change_state_idc(idc, e) {
            let checked = e.target.checked;
            layui.use('layer', function() {
                var layer = layui.layer;
                var load_index = layer.load(1);
                axios
                    .post('/dns_switch/dnspod/', {
                        domain: app.$data.this_domain,
                        idc: idc,
                        idc_state: checked,
                    })
                    .then(response => {
                        result = response.data;
                        var rc = result.rc;
                        if(rc === 0){
                            layer.alert(result.result.msg, {
                                icon: 1,
                                area: '100px',
                                closeBtn: 0
                            })
                        }
                        else{
                            layer.alert(result.result.msg, {
                                icon: 2,
                                area: '100px',
                                closeBtn: 0
                            })
                        }
                    })
                    .catch(error => {
                        layer.alert(error, {icon: 2, area: '100px'})
                    })
                    .finally(() => {
                        layer.close(load_index);
                    })
            })
        },
        change_state_line(line, e) {
            let checked = e.target.checked;
            layui.use('layer', function() {
                var layer = layui.layer;
                var load_index = layer.load(1);
                axios
                    .post('/dns_switch/dnspod/', {
                        domain: app.$data.this_domain,
                        line: line,
                        line_state: checked,
                    })
                    .then(response => {
                        result = response.data;
                        var rc = result.rc;
                        if(rc === 0){
                            layer.alert(result.result.msg, {
                                icon: 1,
                                area: '100px',
                                closeBtn: 0
                            })
                        }
                        else{
                            layer.alert(result.result.msg, {
                                icon: 2,
                                area: '100px',
                                closeBtn: 0
                            })
                        }
                    })
                    .catch(error => {
                        layer.alert(error, {icon: 2, area: '100px'})
                    })
                    .finally(() => {
                        layer.close(load_index);
                    })
            })
        }
    },
    computed: {
        idc_states(){
            let ret_dict = {};
            for(var k in this.idc_states_raw){
                if(this.idc_states_raw[k] === 'enable'){
                    ret_dict[k] = true
                }
                else{
                    ret_dict[k] = false
                }
            }
            return ret_dict
        },
        line_states(){
            let ret_dict = {};
            for(var k in this.line_states_raw){
                if(this.line_states_raw[k] === 'enable'){
                    ret_dict[k] = true
                }
                else{
                    ret_dict[k] = false
                }
            }
            return ret_dict
        }
    }
});
