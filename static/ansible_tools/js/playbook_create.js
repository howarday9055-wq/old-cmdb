;(function ($) {
    var required_message = "该字段不能为空";
    $("#new-playbook-form").validate({
        rules: {
            playbook_name: "required",
            project_name: "required",
            inventory_source: {
                required: true,
                minlength: 3
            },
            inventory_file: "required",
            playbook: "required"
        },
        messages: {
            playbook_name: required_message,
            project_name: required_message,
            inventory_source: {
                required: required_message,
                minlength: required_message
            },
            inventory_file: required_message,
            playbook: required_message
        },
        submitHandler: function(form){
            var post_url = $(form).attr("data-url");
            $(form).attr({
                "action": post_url,
                "method": "POST"
            });
            form.submit();
        }
    });
})(jQuery);