variable "defaults_lambda" {
  type = any
  description = "Lambda default options"
  default = {
    lambda_handler  = "main.lambda_handler"
    lambda_runtime  = "python3.10"
    lambda_timeout = 900
    lambda_memory_size = 1024
    lambda_loglevel    = "INFO"
    attach_to_vpc      = true
  }
}

locals {
  name  = "adl-rti-portal-service-idea"
  short_name = "rti"
  custom_locals = {
    secretname_api = {
      "${var.environment}" = "adl-rti-idea-apikey-${var.environment}"
    }
  }

  secrets_from_aws_to_read = [local.custom_locals.secretname_api[var.environment]]
  lambdas = {
    "createIdea" = {
      lambda_artifact_key = "add_idea.zip"
      lambda_layers = ["arn:aws:lambda:us-east-1:675295724531:layer:adl-shared-rti-service-bcrypt-layer-v3_11:1"]
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service = "apigateway"
          source_arn = "${aws_api_gateway_rest_api.rest_api["apigw1"].execution_arn}/*/*"
        }
      }
      custom_permissions = {
        accesstosecrets = {
          effect = "Allow"
          actions = [
            "secretsmanager:GetSecretValue"
          ]
          resources = [
            "*"
          ]
        }
      }
      lambda_environment_variables = {
        SECRET_VALUE = "adl-rti-rds-${var.environment}-apps"
      }
    }

    "getIdeas" = {
      lambda_artifact_key = "get_all_ideas.zip"
      lambda_layers = ["arn:aws:lambda:us-east-1:675295724531:layer:adl-shared-rti-service-bcrypt-layer-v3_11:1"]
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service = "apigateway"
          source_arn = "${aws_api_gateway_rest_api.rest_api["apigw1"].execution_arn}/*/*"
        }
      }
      custom_permissions = {
        accesstosecrets = {
          effect = "Allow"
          actions = [
            "secretsmanager:GetSecretValue"
          ]
          resources = [
            "*"
          ]
        }
      }
      lambda_environment_variables = {
        SECRET_VALUE = "adl-rti-rds-${var.environment}-apps"
      }
    }

    "getIdeaById" = {
      lambda_artifact_key = "get_idea_by_id.zip"
      lambda_layers = ["arn:aws:lambda:us-east-1:675295724531:layer:adl-shared-rti-service-bcrypt-layer-v3_11:1"]
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service = "apigateway"
          source_arn = "${aws_api_gateway_rest_api.rest_api["apigw1"].execution_arn}/*/*"
        }
      }
      custom_permissions = {
        accesstosecrets = {
          effect = "Allow"
          actions = [
            "secretsmanager:GetSecretValue"
          ]
          resources = [
            "*"
          ]
        }
      }
      lambda_environment_variables = {
        SECRET_VALUE = "adl-rti-rds-${var.environment}-apps"
      }
    }

    "updateIdea" = {
      lambda_artifact_key = "update_idea.zip"
      lambda_layers = ["arn:aws:lambda:us-east-1:675295724531:layer:adl-shared-rti-service-bcrypt-layer-v3_11:1"]
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service = "apigateway"
          source_arn = "${aws_api_gateway_rest_api.rest_api["apigw1"].execution_arn}/*/*"
        }
      }
      custom_permissions = {
        accesstosecrets = {
          effect = "Allow"
          actions = [
            "secretsmanager:GetSecretValue"
          ]
          resources = [
            "*"
          ]
        }
      }
      lambda_environment_variables = {
        SECRET_VALUE = "adl-rti-rds-${var.environment}-apps"
      }
    }

    "deleteIdea" = {
      lambda_artifact_key = "delete_idea.zip"
      lambda_layers = ["arn:aws:lambda:us-east-1:675295724531:layer:adl-shared-rti-service-bcrypt-layer-v3_11:1"]
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service    = "apigateway"
          source_arn = "${aws_api_gateway_rest_api.rest_api["apigw1"].execution_arn}/*/*"
        }
      }
      custom_permissions = {
        accesstosecrets = {
          effect = "Allow"
          actions = [
            "secretsmanager:GetSecretValue"
          ]
          resources = [
            "*"
          ]
        }
      }
      lambda_environment_variables = {
        SECRET_VALUE = "adl-rti-rds-${var.environment}-apps"
      }
    }

    "comments" = {
      lambda_artifact_key = "comments.zip"
      lambda_layers = ["arn:aws:lambda:us-east-1:675295724531:layer:adl-shared-rti-service-bcrypt-layer-v3_11:1"]
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service    = "apigateway"
          source_arn = "${aws_api_gateway_rest_api.rest_api["apigw1"].execution_arn}/*/*"
        }
      }
      custom_permissions = {
        accesstosecrets = {
          effect = "Allow"
          actions = [
            "secretsmanager:GetSecretValue"
          ]
          resources = [
            "*"
          ]
        }
      }
      lambda_environment_variables = {
        SECRET_VALUE = "adl-rti-rds-${var.environment}-apps"
      }
    }

    "studyDetails" = {
      lambda_artifact_key = "study_details.zip"
      lambda_layers = ["arn:aws:lambda:us-east-1:675295724531:layer:adl-shared-rti-service-bcrypt-layer-v3_11:1"]
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service    = "apigateway"
          source_arn = "${aws_api_gateway_rest_api.rest_api["apigw1"].execution_arn}/*/*"
        }
      }
      custom_permissions = {
        accesstosecrets = {
          effect = "Allow"
          actions = [
            "secretsmanager:GetSecretValue"
          ]
          resources = [
            "*"
          ]
        }
      }
      lambda_environment_variables = {
        SECRET_VALUE = "adl-rti-rds-${var.environment}-apps"
      }
    }

    "exportIdea" = {
      lambda_artifact_key = "export_idea.zip"
      lambda_layers = ["arn:aws:lambda:us-east-1:675295724531:layer:adl-shared-rti-service-bcrypt-layer-v3_11:1"]
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service    = "apigateway"
          source_arn = "${aws_api_gateway_rest_api.rest_api["apigw1"].execution_arn}/*/*"
        }
      }
      custom_permissions = {
        accesstosecrets = {
          effect = "Allow"
          actions = [
            "secretsmanager:GetSecretValue"
          ]
          resources = [
            "*"
          ]
        }
      }
      lambda_environment_variables = {
        SECRET_VALUE = "adl-rti-rds-${var.environment}-apps"
      }
    }

    "ideaWorkflow" = {
      lambda_artifact_key = "idea_workflow.zip"
      lambda_layers = ["arn:aws:lambda:us-east-1:675295724531:layer:adl-shared-rti-service-bcrypt-layer-v3_11:1"]
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service    = "apigateway"
          source_arn = "${aws_api_gateway_rest_api.rest_api["apigw1"].execution_arn}/*/*"
        }
      }
      custom_permissions = {
        accesstosecrets = {
          effect = "Allow"
          actions = [
            "secretsmanager:GetSecretValue"
          ]
          resources = [
            "*"
          ]
        }
      }
      lambda_environment_variables = {
        SECRET_VALUE = "adl-rti-rds-${var.environment}-apps"
      }
    }

    "getUserDetails" = {
      lambda_artifact_key = "user_details.zip"
      lambda_layers = ["arn:aws:lambda:us-east-1:675295724531:layer:adl-shared-rti-service-bcrypt-layer-v3_11:1"]
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service    = "apigateway"
          source_arn = "${aws_api_gateway_rest_api.rest_api["apigw1"].execution_arn}/*/*"
        }
      }
      custom_permissions = {
        accesstosecrets = {
          effect = "Allow"
          actions = [
            "secretsmanager:GetSecretValue"
          ]
          resources = [
            "*"
          ]
        }
      }
      lambda_environment_variables = {
        SECRET_VALUE = "adl-rti-rds-${var.environment}-apps"
      }
    }

    "getAuditLogs" = {
      lambda_artifact_key = "audit_logs.zip"
      lambda_layers = ["arn:aws:lambda:us-east-1:675295724531:layer:adl-shared-rti-service-bcrypt-layer-v3_11:1"]
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service    = "apigateway"
          source_arn = "${aws_api_gateway_rest_api.rest_api["apigw1"].execution_arn}/*/*"
        }
      }
      custom_permissions = {
        accesstosecrets = {
          effect = "Allow"
          actions = [
            "secretsmanager:GetSecretValue"
          ]
          resources = [
            "*"
          ]
        }
      }
      lambda_environment_variables = {
        SECRET_VALUE = "adl-rti-rds-${var.environment}-apps"
      }
    }

    "authorizer" = {
      lambda_artifact_key = "authorizer.zip"
      lambda_layers = ["arn:aws:lambda:us-east-1:675295724531:layer:adl-shared-rti-service-bcrypt-layer-v3_11:1"]
      secrets_from_aws = [local.custom_locals.secretname_api[var.environment]]
      lambda_memory_size = 256
      lambda_environment_variables = {
        SECRET_NAME = local.secrets_from_aws[local.custom_locals.secretname_api[var.environment]].name
        SECRET_PARAM = "xapikey"
      }
      lambda_handler = "src/lambdas/authorizer/main.lambda_handler"
      lambda_triggers = {
        AllowExecutionFromAPIGateway = {
          service = "apigateway"
          source_arn = "${aws_api_gateway_rest_api.rest_api["apigw1"].execution_arn}/*/*"
        }
      }
    }
  }

  apigwsv1 = {
    "apigw1" = {
      api_domain_name = var.certificate_name
      create_friendly_api_r53_record = false
      api_spec_name = "${local.name}.yml"
      binary_media_types = [
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
      ]

      api_spec_vars = {
        createIdea        = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-createIdea-${var.environment}/invocations"
        getIdeas          = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-getIdeas-${var.environment}/invocations"
        updateIdea        = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-updateIdea-${var.environment}/invocations"
        getIdeaById       = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-getIdeaById-${var.environment}/invocations"
        deleteIdea        = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-deleteIdea-${var.environment}/invocations"
        createComment     = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-comments-${var.environment}/invocations"
        getComments       = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-comments-${var.environment}/invocations"
        updateComment     = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-comments-${var.environment}/invocations"
        deleteComment     = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-comments-${var.environment}/invocations"
        createStudyDetail = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-studyDetails-${var.environment}/invocations"
        getStudyDetails   = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-studyDetails-${var.environment}/invocations"
        updateStudyDetail = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-studyDetails-${var.environment}/invocations"
        deleteStudyDetail = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-studyDetails-${var.environment}/invocations"
        exportIdea        = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-exportIdea-${var.environment}/invocations"
        ideaWorkflow      = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-ideaWorkflow-${var.environment}/invocations"
        getUserDetails    = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-getUserDetails-${var.environment}/invocations"
        getAuditLogs      = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-getAuditLogs-${var.environment}/invocations"
        authorizerLambda  = "arn:${data.aws_partition.current.partition}:apigateway:${data.aws_region.current.name}:lambda:path/2015-03-31/functions/arn:${data.aws_partition.current.partition}:lambda:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:function:${local.name}-authorizer-${var.environment}/invocations"
      }
    }
  }
}