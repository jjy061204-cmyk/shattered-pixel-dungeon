/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 30층 요그제바 분체의 변신 컷씬 (12-28, 사용자 요청: 고룡 입장 같은 연출)
 *  방 가운데로 → 줄이 내려와 몸을 매닮 → 네 귀퉁이 균열에서 힘이 이어지고 벽이 위·옆·아래 차례로 무너짐 → 빛에 삼켜짐
 *  → 큰 기사의 몸이 맞춰짐 → 날개를 펴고 울부짖음 → 카메라가 영웅에게 돌아옴
 *  뒤로 가기를 누르면 건너뜀
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.levels;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.YogFragment;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Lightning;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.YogFragmentSprite;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.ui.BossHealthBar;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.noosa.Camera;
import com.watabou.noosa.Game;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;

import java.util.ArrayList;

public class FragmentShift extends Window {

	private static FragmentShift instance;

	private static final float T_HANG = 0.75f, T_WALL = 1.35f, WALL_GAP = 0.55f, T_FLASH = 3.1f, T_ROAR = 4.75f, T_BACK = 6.2f, T_END = 6.9f;

	private final YogFragment boss;
	private final DimensionBossLevel level;

	private float t = 0, arc = 0;
	private int wave = 0;
	private boolean moved, hung, shifted, roared, back, done;

	private FragmentShift( YogFragment boss ){
		super();
		//보이지 않는 창: 화면을 덮어 조작만 막음
		chrome.visible = false;
		shadow.visible = false;
		this.boss = boss;
		level = (DimensionBossLevel) Dungeon.level;
		instance = this;
	}

	//게임 진행 스레드에서 부름. 틀 수 있으면 참 (끝나면 분체의 차례를 넘김)
	public static boolean start( final YogFragment boss ){
		if (instance != null || !(Game.scene() instanceof GameScene) || !(Dungeon.level instanceof DimensionBossLevel)) return false;
		Game.runOnRenderThread( new Callback() {
			@Override
			public void call() {
				GameScene.show( new FragmentShift( boss ) );
			}
		} );
		return true;
	}

	public static boolean running(){
		return instance != null;
	}

	private YogFragmentSprite knight(){
		return boss.sprite instanceof YogFragmentSprite ? (YogFragmentSprite) boss.sprite : null;
	}

	@Override
	public void update() {
		super.update();
		if (done) return;
		t += Game.elapsed;

		if (!moved){
			moved = true;
			boss.toCenter();
			PointF p = DungeonTilemap.tileCenterToWorld( level.centerCell() );
			Camera.main.panTo( new PointF( p.x, p.y - 10 ), 3f );
		}

		//줄이 내려와 몸을 매닮
		if (!hung && t >= T_HANG){
			hung = true;
			if (knight() != null) knight().rage();
			Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 1f, 0.6f );
		}

		//네 귀퉁이 균열에서 힘의 가지가 이어짐
		if (hung && !shifted){
			arc -= Game.elapsed;
			if (arc <= 0 && knight() != null){
				arc = 0.4f;
				ArrayList<Lightning.Arc> arcs = new ArrayList<>();
				for (int r : level.riftCells()) arcs.add( new Lightning.Arc( DungeonTilemap.raisedTileCenterToWorld( r ), knight().heart() ) );
				if (knight().parent != null) knight().parent.add( new Lightning( arcs, null ) );
				Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 0.4f, 0.8f );
			}
		}

		while (wave < 3 && t >= T_WALL + wave * WALL_GAP){
			level.crumbleWave( wave );
			if (wave == 0) level.widen( DimensionBossLevel.WIDE_OPEN );
			wave++;
		}

		//빛에 삼켜지고 큰 기사의 몸이 맞춰짐
		if (!shifted && t >= T_FLASH){
			shifted = true;
			shift( true );
		}

		if (!roared && t >= T_ROAR){
			roared = true;
			if (knight() != null) knight().bellow();
			PixelScene.shake( 4, 1.4f );
			Sample.INSTANCE.play( Assets.Sounds.CHALLENGE, 1f, 0.5f );
			Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.6f, 0.6f );
			BossHealthBar.bleed( true );
		}

		if (!back && t >= T_BACK){
			back = true;
			if (Dungeon.hero.sprite != null) Camera.main.panFollow( Dungeon.hero.sprite, 3f );
		}

		if (t >= T_END) finish();
	}

	private void shift( boolean show ){
		boss.grow();
		if (knight() == null) return;
		knight().transform( false );
		if (!show) return;
		GameScene.flash( 0xB48CFF );
		CellEmitter.get( boss.pos ).burst( ShadowParticle.UP, 24 );
		knight().materialize();
		PixelScene.shake( 3, 0.6f );
		Sample.INSTANCE.play( Assets.Sounds.BLAST, 1f, 0.8f );
		Sample.INSTANCE.play( Assets.Sounds.TELEPORT, 1f, 0.5f );
	}

	private void finish(){
		if (done) return;
		done = true;
		if (wave == 0) level.widen( DimensionBossLevel.WIDE_OPEN );
		if (!shifted){
			shifted = true;
			shift( false );
		}
		BossHealthBar.bleed( true );
		if (Dungeon.hero.sprite != null) Camera.main.panFollow( Dungeon.hero.sprite, 5f );
		if (instance == this) instance = null;
		boss.finishBreakout();
		hide();
		boss.resume();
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
