-- Client-only listening check for an existing sound-design one-shot bank.
-- Change these three settings together to match the resource and Dat54.
local bank = [[DLC_CUPPA_CRIES\cuppa_cries]]
local soundSet = 'cuppa_cries_set'
local events = { 'startle_high_v7', 'panic_break_v7', 'larynx_v7', 'hoarse_v7' }
local command = 'vocalcheck'

local pending, requested, loaded, current = false, false, false, nil
local generation = 0

local function finish(interrupt)
    if current ~= nil then
        if interrupt then StopSound(current) end
        ReleaseSoundId(current)
        current = nil
    end
end

local function releaseBank()
    if requested then
        ReleaseNamedScriptAudioBank(bank)
        requested, loaded = false, false
    end
end

local function cancel()
    generation = generation + 1
    pending = false
    finish(true)
    if not loaded then releaseBank() end
end

RegisterCommand(command, function(_, args)
    if args[1] == 'stop' then cancel() return end
    local event = events[tonumber(args[1])]
    local mode = args[2] or 'ui'
    if not event or (mode ~= 'ui' and mode ~= 'here' and mode ~= 'me') then
        print(('Use /%s 1-%d [ui|here|me] or /%s stop'):format(command, #events, command))
        return
    end
    -- Replace the previous local audition. A single worker owns bank loading.
    cancel()
    pending = { event = event, mode = mode, token = generation }
end, false)

CreateThread(function()
    while true do
        if current ~= nil and HasSoundFinished(current) then finish(false) end
        if pending then
            local job = pending
            pending = false
            local start = GetGameTimer()
            while not loaded and generation == job.token do
                requested = true
                loaded = RequestScriptAudioBank(bank, false)
                if loaded or GetGameTimer() - start >= 3000 then break end
                Wait(25)
            end
            if generation == job.token then
                if not loaded then
                    releaseBank()
                    print('Could not load audio bank ' .. bank)
                else
                    local id = GetSoundId()
                    if id == nil or id < 0 then
                        print('No available sound ID')
                    else
                        current = id
                        if job.mode == 'here' then
                            local pos = GetEntityCoords(PlayerPedId())
                            PlaySoundFromCoord(id, job.event, pos.x, pos.y, pos.z, soundSet, false, 35, false)
                        elseif job.mode == 'me' then
                            PlaySoundFromEntity(id, job.event, PlayerPedId(), soundSet, false, 0)
                        else
                            PlaySoundFrontend(id, job.event, soundSet, false)
                        end
                    end
                end
            end
        end
        Wait(25)
    end
end)

AddEventHandler('onClientResourceStop', function(resource)
    if resource ~= GetCurrentResourceName() then return end
    cancel()
    releaseBank()
end)
