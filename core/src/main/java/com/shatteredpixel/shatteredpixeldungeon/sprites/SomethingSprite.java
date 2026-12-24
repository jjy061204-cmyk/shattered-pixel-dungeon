/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 수수께끼의 무언가: 원작 혼돈 정령 도트를 검은 연기 빛으로 물들인 것 (tools/art-src/tools/something.py)
 */

package com.shatteredpixel.shatteredpixeldungeon.sprites;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.SmokeParticle;
import com.watabou.noosa.TextureFilm;
import com.watabou.noosa.particles.Emitter;

public class SomethingSprite extends MobSprite {

	private Emitter smoke;

	public SomethingSprite() {
		super();

		texture( Assets.Sprites.SOMETHING );

		TextureFilm frames = new TextureFilm( texture, 12, 14 );

		idle = new Animation( 6, true );
		idle.frames( frames, 0, 1, 2, 1 );

		run = new Animation( 8, true );
		run.frames( frames, 0, 1, 3 );

		attack = new Animation( 15, false );
		attack.frames( frames, 4, 5, 6 );

		zap = attack.clone();

		die = new Animation( 15, false );
		die.frames( frames, 7, 8, 9, 10, 11, 12, 13, 12 );

		play( idle );
	}

	@Override
	public void link( Char ch ) {
		super.link( ch );
		if (smoke == null) {
			smoke = emitter();
			smoke.pour( SmokeParticle.FACTORY, 0.2f );
		}
	}

	@Override
	public void update() {
		super.update();
		if (smoke != null) smoke.visible = visible;
	}

	@Override
	public void die() {
		super.die();
		if (smoke != null) smoke.on = false;
	}

	@Override
	public void kill() {
		super.kill();
		if (smoke != null) smoke.killAndErase();
	}

	@Override
	public int blood() {
		return 0xFF1A1820;
	}
}
