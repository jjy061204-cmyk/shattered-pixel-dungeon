/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 25층 붉은 고룡 입장 컷씬
 *
 *  영웅이 보스 방에 들어서면(입구는 이미 무너짐) 조작을 잠그고:
 *   1) 입구 쪽 양옆 화로 기둥부터 위로, 마지막에 북쪽 벽 횃불이 차례로 켜지며 방이 밝아짐
 *   2) 카메라가 둥지에 잠든 고룡에게로 — 둥지 고리가 달아오르며 고룡의 온몸이 한꺼번에 드러남
 *   3) 고룡이 눈을 뜨고 몸을 일으킴 → 날개를 활짝 펴고 포효 (땅이 크게 울리고 횃불이 일렁임)
 *   4) 카메라가 영웅에게 돌아오며 고룡 전용 체력바가 차오름
 *  게임 시간은 흐르지 않음 (영웅이 움직이지 않으니 고룡도 움직이지 않음). 1.2초 뒤부터 화면을 누르면 건너뜀
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.levels;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.RedDragon;
import com.shatteredpixel.shatteredpixeldungeon.sprites.RedDragonSprite;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.ui.BossHealthBar;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.noosa.Camera;
import com.watabou.noosa.Game;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.PointF;

public class DragonIntro extends Window {

	private static DragonIntro instance;

	private static final float WAVE0 = 0.5f, WAVE_GAP = 0.24f;
	private static final float T_PAN = 0.8f;
	//카메라가 다가가는 동안 둥지가 달아오름
	private static final float T_NEST = 1.0f;
	private static final float T_WAKE = WAVE0 + WAVE_GAP * (DragonBossLevel.TORCH_WAVES - 1) + 0.5f;
	private static final float T_ROAR = T_WAKE + 0.75f;
	private static final float T_BACK = T_ROAR + 1.75f;
	private static final float T_END = T_BACK + 0.7f;

	private final DragonBossLevel level;
	private final RedDragon dragon;

	private float t = 0;
	private int wave = 0;
	private boolean panned, nestLit, woke, roared, barShown, done;

	public DragonIntro( DragonBossLevel level, RedDragon dragon ){
		super();
		//보이지 않는 창: 화면을 덮어 조작만 막음
		chrome.visible = false;
		shadow.visible = false;
		this.level = level;
		this.dragon = dragon;
		instance = this;
		if (dragon.sprite instanceof RedDragonSprite) ((RedDragonSprite) dragon.sprite).doze();
	}

	public static boolean running(){
		return instance != null;
	}

	@Override
	public void update() {
		super.update();
		if (done) return;
		t += Game.elapsed;

		while (wave < DragonBossLevel.TORCH_WAVES && t >= WAVE0 + wave * WAVE_GAP){
			level.igniteWave( wave, true );
			wave++;
		}

		if (!panned && t >= T_PAN){
			panned = true;
			//고룡 그림 한가운데(몸 칸보다 위로 솟음)로
			PointF p = DungeonTilemap.tileCenterToWorld( dragon.pos );
			Camera.main.panTo( new PointF( p.x, p.y - 24 ), 2.4f );
		}

		if (!nestLit && t >= T_NEST){
			nestLit = true;
			level.revealNest( dragon );
		}

		if (!woke && t >= T_WAKE){
			woke = true;
			if (dragon.sprite instanceof RedDragonSprite) ((RedDragonSprite) dragon.sprite).wakeUp();
			Sample.INSTANCE.play( Assets.Sounds.CHALLENGE, 0.45f, 0.4f );
		}

		if (!roared && t >= T_ROAR){
			roared = true;
			dragon.introRoar();
			level.flareTorches();
		}

		if (!barShown && t >= T_BACK){
			barShown = true;
			BossHealthBar.assignBoss( dragon );
			BossHealthBar.playIntroFill();
			if (Dungeon.hero.sprite != null) Camera.main.panFollow( Dungeon.hero.sprite, 2.5f );
		}

		if (t >= T_END) finish();
	}

	private void finish(){
		if (done) return;
		done = true;
		if (!nestLit){
			nestLit = true;
			level.revealNest( dragon );
		}
		while (wave < DragonBossLevel.TORCH_WAVES) level.igniteWave( wave++, false );
		level.finishLighting();
		if (dragon.sprite instanceof RedDragonSprite){
			RedDragonSprite s = (RedDragonSprite) dragon.sprite;
			if (s.dozing() || !roared){
				//건너뜀: 바로 선 자세로
				if (!roared) dragon.introRoar();
				else s.idle();
			}
		} else if (!roared){
			dragon.introRoar();
		}
		if (!barShown){
			BossHealthBar.assignBoss( dragon );
			BossHealthBar.playIntroFill();
		}
		if (Dungeon.hero.sprite != null) Camera.main.panFollow( Dungeon.hero.sprite, 5f );
		if (instance == this) instance = null;
		hide();
	}

	@Override
	public void onBackPressed() {
		if (t > 1.2f) finish();
	}

	@Override
	public void destroy() {
		super.destroy();
		if (instance == this) instance = null;
	}
}
